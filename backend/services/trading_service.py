"""
Service for handling energy trading operations.

Handles energy requests, seller matching, and atomic trade execution.
Integrates wallet operations (debit buyer, credit seller) atomically with trades.
"""
import logging
import uuid
from decimal import Decimal
from typing import Dict, List, Optional, Tuple

from django.utils import timezone
from django.conf import settings

from backend.apps.energy_trading.models import (
    Prosumer,
    EnergyData,
    EnergyListing,
    Transaction,
)
from backend.apps.blockchain.services.web3_service import get_web3_service
from backend.apps.blockchain.services.event_listener import BlockchainEventListener

logger = logging.getLogger(__name__)


from backend.utils.trade_utils import generate_trade_id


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
        # Get active listings with price <= max_price that are linked to the blockchain
        # (Listings without blockchain_listing_id are from simulation/mirror only and cannot be traded on-chain.)
        active_listings = EnergyListing.objects.filter(
            is_active=True,
            blockchain_listing_id__isnull=False,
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
    def execute_trade(
        buyer_id: int,
        required_units: Decimal,
        max_price_per_kwh: Decimal
    ) -> Tuple[Optional[Dict], Optional[str]]:
        """
        Execute an energy trade atomically.
        
        Finds the best seller (lowest price), executes the trade ON-CHAIN, and syncs it back.
        
        Args:
            buyer_id: ID of the buyer prosumer
            required_units: Required energy units in kWh
            max_price_per_kwh: Maximum price per kWh (in wei)
            
        Returns:
            Tuple of (result_dict, error_message).
            result_dict contains:
                - "transaction": Transaction model instance
                - "tx_hash": str
                - "block_number": int
                - "gas_used": int
                - "polygonscan_url": str
                - "event_data": dict
            If error, result_dict is None and error_message is set.
        """
        try:
            # Get buyer
            try:
                buyer = Prosumer.objects.get(id=buyer_id, is_active=True)
            except Prosumer.DoesNotExist:
                return None, f"Buyer prosumer {buyer_id} not found or inactive"

            if not buyer.wallet_address:
                return None, "Buyer does not have an associated blockchain wallet address"

            # Check off-chain token balance
            from backend.utils.trade_utils import calculate_tokens_for_energy
            from backend.apps.energy_trading.models import Wallet
            
            estimated_tokens = calculate_tokens_for_energy(float(required_units))
            buyer_wallet, _ = Wallet.objects.get_or_create(user=buyer.user)
            
            if buyer_wallet.token_balance < float(estimated_tokens):
                return None, f"Insufficient WTX tokens. Required: {estimated_tokens}, Available: {buyer_wallet.token_balance}"

            # Find eligible sellers (from mirrored DB listings)
            eligible_sellers = TradingService.find_eligible_sellers(
                required_units=required_units,
                max_price_per_kwh=max_price_per_kwh,
                exclude_prosumer_id=buyer_id,
            )

            if not eligible_sellers:
                return None, "No eligible sellers found with sufficient surplus and price within limit"

            # Choose best seller (lowest price - first in sorted list)
            best_seller = eligible_sellers[0]
            seller = Prosumer.objects.get(id=best_seller["prosumer_id"])
            listing: EnergyListing = best_seller["listing"]

            if listing.blockchain_listing_id is None:
                return None, "Listing is not linked to blockchain (missing blockchain_listing_id)"

            # Verify listing still has enough available (mirrored state)
            listing.refresh_from_db()
            if float(listing.available_amount) < float(required_units):
                return None, "Seller no longer has sufficient energy available in listing"

            # Calculate on-chain price in wei
            price_per_kwh = Decimal(best_seller["price_per_kwh"])
            total_price_wei = int(price_per_kwh * required_units)

            # Convert kWh to on-chain units (scaled by 1e18)
            from decimal import Decimal as _D

            energy_amount_wei = int(_D(str(required_units)) * _D("1e18"))

            web3_service = get_web3_service()

            # Execute buyEnergy on-chain
            onchain_result = web3_service.buy_energy(
                wallet_address=buyer.wallet_address,
                listing_id=int(listing.blockchain_listing_id),
                energy_amount=energy_amount_wei,
                total_price=total_price_wei,
            )

            if not onchain_result.get("success"):
                error_msg = onchain_result.get("error", "Unknown error during on-chain trade execution")
                return None, error_msg

            # After confirmation, sync blockchain state into Django
            listener = BlockchainEventListener()
            event_data = onchain_result.get("event_data") or {}

            # Sync listing (source of truth is blockchain)
            listener.sync_listing_from_blockchain(int(listing.blockchain_listing_id))

            # Sync transaction using transactionId from event, if available
            tx_model: Optional[Transaction] = None
            tx_blockchain_id = event_data.get("transactionId")
            if tx_blockchain_id is not None:
                tx_model = listener.sync_transaction_from_blockchain(int(tx_blockchain_id))

            # Fallback: no specific transactionId from event
            if tx_model is None:
                logger.warning(
                    "EnergyTraded event did not yield a synced Transaction model. "
                    f"event_data={event_data}"
                )

            result_dict: Dict = {
                "transaction": tx_model,
                "tx_hash": onchain_result["tx_hash"],
                "block_number": onchain_result["block_number"],
                "gas_used": onchain_result["gas_used"],
                "polygonscan_url": onchain_result["polygonscan_url"],
                "event_data": event_data,
            }

            logger.info(
                "On-chain trade executed and synced. "
                f"buyer_id={buyer.id}, seller_id={seller.id}, "
                f"listing_id={listing.blockchain_listing_id}, "
                f"tx_hash={result_dict['tx_hash']}, "
                f"block={result_dict['block_number']}, gas_used={result_dict['gas_used']}"
            )

            return result_dict, None

        except Exception as e:
            logger.error(f"Error executing on-chain trade: {e}", exc_info=True)
            return None, f"Error executing trade: {str(e)}"
