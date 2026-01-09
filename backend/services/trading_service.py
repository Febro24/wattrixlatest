"""
Service for handling energy trading operations.

Handles energy requests, seller matching, and atomic trade execution.
"""
import logging
from decimal import Decimal
from typing import Dict, List, Optional, Tuple
from django.db import transaction as db_transaction
from django.utils import timezone
from django.db.models import Q, F

from backend.apps.energy_trading.models import Prosumer, EnergyData, EnergyListing, Transaction

logger = logging.getLogger(__name__)


class TradingService:
    """
    Service for energy trading operations.
    """
    
    @staticmethod
    def find_eligible_sellers(
        required_units: Decimal,
        max_price_per_kwh: Decimal,
        exclude_prosumer_id: Optional[int] = None
    ) -> List[Dict]:
        """
        Find eligible sellers who have surplus energy and price <= max_price.
        
        Args:
            required_units: Required energy units in kWh
            max_price_per_kwh: Maximum price per kWh (in wei)
            exclude_prosumer_id: Prosumer ID to exclude from results
            
        Returns:
            List of eligible sellers with their listings, sorted by price (lowest first)
        """
        # Get active listings with price <= max_price
        active_listings = EnergyListing.objects.filter(
            is_active=True,
            available_amount__gte=required_units,
            price_per_kwh__lte=max_price_per_kwh
        ).select_related('prosumer', 'prosumer__user')
        
        if exclude_prosumer_id:
            active_listings = active_listings.exclude(prosumer_id=exclude_prosumer_id)
        
        # Get eligible sellers based on listing available_amount
        # NOTE: If a listing has available_amount > 0, it means the seller has energy to sell
        # We trust the listing's available_amount rather than checking latest surplus
        # because listings are updated when trades occur
        eligible_sellers = []
        for listing in active_listings:
            # Check if listing has sufficient available amount
            if float(listing.available_amount) >= float(required_units):
                eligible_sellers.append({
                    'listing_id': listing.id,
                    'prosumer_id': listing.prosumer.id,
                    'prosumer_username': listing.prosumer.user.username,
                    'house_address': listing.prosumer.house_address,
                    'available_amount': float(listing.available_amount),
                    'price_per_kwh': float(listing.price_per_kwh),
                    'listing': listing,
                })
        
        # Sort by price (lowest first)
        eligible_sellers.sort(key=lambda x: x['price_per_kwh'])
        
        return eligible_sellers
    
    @staticmethod
    @db_transaction.atomic
    def execute_trade(
        buyer_id: int,
        required_units: Decimal,
        max_price_per_kwh: Decimal
    ) -> Tuple[Optional[Transaction], Optional[str]]:
        """
        Execute an energy trade atomically.
        
        Finds the best seller (lowest price), executes the trade, and records the transaction.
        
        Args:
            buyer_id: ID of the buyer prosumer
            required_units: Required energy units in kWh
            max_price_per_kwh: Maximum price per kWh (in wei)
            
        Returns:
            Tuple of (Transaction object, error_message)
            If error, Transaction is None and error_message is set
        """
        try:
            # Get buyer
            try:
                buyer = Prosumer.objects.select_for_update().get(id=buyer_id, is_active=True)
            except Prosumer.DoesNotExist:
                return None, f"Buyer prosumer {buyer_id} not found or inactive"
            
            # Find eligible sellers
            eligible_sellers = TradingService.find_eligible_sellers(
                required_units=required_units,
                max_price_per_kwh=max_price_per_kwh,
                exclude_prosumer_id=buyer_id
            )
            
            if not eligible_sellers:
                return None, "No eligible sellers found with sufficient surplus and price within limit"
            
            # Choose best seller (lowest price - first in sorted list)
            best_seller = eligible_sellers[0]
            seller = Prosumer.objects.select_for_update().get(id=best_seller['prosumer_id'])
            listing = best_seller['listing']
            
            # Verify seller still has enough available
            if float(listing.available_amount) < float(required_units):
                return None, "Seller no longer has sufficient energy available"
            
            # Verify listing still has enough available
            # NOTE: We trust the listing's available_amount as the source of truth
            # The listing is updated atomically when trades occur
            listing.refresh_from_db()
            if float(listing.available_amount) < float(required_units):
                return None, "Seller no longer has sufficient energy available in listing"
            
            # Calculate price
            price_per_kwh = Decimal(best_seller['price_per_kwh'])
            total_price = price_per_kwh * required_units
            
            # Execute trade atomically
            from django.db.models import F
            
            # 1. Update listing available amount (this is the source of truth)
            # The listing's available_amount already represents what can be sold
            
            # 2. Update listing available amount
            EnergyListing.objects.filter(id=listing.id).update(
                available_amount=F('available_amount') - required_units
            )
            listing.refresh_from_db()
            
            # If listing is fully sold, deactivate it
            if float(listing.available_amount) <= 0:
                listing.is_active = False
                listing.save(update_fields=['is_active'])
            
            # 3. Add to buyer's energy balance
            Prosumer.objects.filter(id=buyer.id).update(
                energy_balance=F('energy_balance') + required_units,
                total_energy_bought=F('total_energy_bought') + required_units
            )
            buyer.refresh_from_db()
            
            # 4. Update seller totals
            Prosumer.objects.filter(id=seller.id).update(
                total_energy_sold=F('total_energy_sold') + required_units
            )
            seller.refresh_from_db()
            
            # 5. Record transaction
            trade_transaction = Transaction.objects.create(
                listing=listing,
                buyer=buyer,
                seller=seller,
                energy_amount=required_units,
                total_price=total_price,
                price_per_kwh=price_per_kwh,
                timestamp=timezone.now()
            )
            
            logger.info(
                f"Trade executed: {required_units} kWh from prosumer {seller.id} "
                f"to prosumer {buyer.id} at {price_per_kwh} wei/kWh"
            )
            
            return trade_transaction, None
            
        except Exception as e:
            logger.error(f"Error executing trade: {e}", exc_info=True)
            return None, f"Error executing trade: {str(e)}"
