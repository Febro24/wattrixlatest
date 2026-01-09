"""
Service for dynamic energy pricing based on date, demand, and supply.

Implements date-based pricing that varies day-to-day, considering:
- Base price
- Demand vs surplus ratio
- Historical trends
- Optional: weather/generation patterns
"""
import logging
from decimal import Decimal
from datetime import datetime, date
from typing import Dict, Optional
from django.db.models import Sum, Avg, Q
from django.utils import timezone
from datetime import timedelta

from backend.apps.energy_trading.models import EnergyData, EnergyListing, Prosumer

logger = logging.getLogger(__name__)


class PricingService:
    """
    Service for calculating dynamic energy prices.
    """
    
    # Base price in wei (0.001 ETH = 1000000000000000 wei)
    BASE_PRICE_WEI = Decimal('1000000000000000')
    
    # Price variation factors
    MIN_PRICE_MULTIPLIER = Decimal('0.5')  # 50% of base
    MAX_PRICE_MULTIPLIER = Decimal('2.0')   # 200% of base
    
    @staticmethod
    def calculate_dynamic_price(
        target_date: Optional[date] = None,
        prosumer_id: Optional[int] = None
    ) -> Decimal:
        """
        Calculate dynamic price for a given date.
        
        Price varies based on:
        1. Date (day of week, seasonal patterns)
        2. Demand vs supply ratio
        3. Historical price trends
        
        Args:
            target_date: Date to calculate price for (default: today)
            prosumer_id: Optional prosumer ID for personalized pricing
            
        Returns:
            Price per kWh in wei
        """
        if target_date is None:
            target_date = timezone.now().date()
        
        # Get base price multiplier based on date
        date_multiplier = PricingService._get_date_multiplier(target_date)
        
        # Get demand/supply multiplier
        demand_supply_multiplier = PricingService._get_demand_supply_multiplier(target_date)
        
        # Calculate final price
        price_multiplier = date_multiplier * demand_supply_multiplier
        
        # Clamp to min/max range
        price_multiplier = max(
            PricingService.MIN_PRICE_MULTIPLIER,
            min(PricingService.MAX_PRICE_MULTIPLIER, price_multiplier)
        )
        
        final_price = PricingService.BASE_PRICE_WEI * price_multiplier
        
        logger.debug(
            f"Calculated price for {target_date}: "
            f"date_mult={date_multiplier:.2f}, "
            f"ds_mult={demand_supply_multiplier:.2f}, "
            f"final={final_price}"
        )
        
        return final_price.quantize(Decimal('1'))  # Round to integer wei
    
    @staticmethod
    def _get_date_multiplier(target_date: date) -> Decimal:
        """
        Get price multiplier based on date patterns.
        
        Factors:
        - Weekday vs weekend (higher demand on weekdays)
        - Day of month (arbitrary variation for realism)
        
        Returns:
            Multiplier (0.5 to 2.0)
        """
        # Weekday multiplier (higher on weekdays)
        weekday = target_date.weekday()  # 0=Monday, 6=Sunday
        if weekday < 5:  # Weekday
            weekday_mult = Decimal('1.1')  # 10% higher
        else:  # Weekend
            weekday_mult = Decimal('0.9')  # 10% lower
        
        # Day of month variation (simulates monthly patterns)
        day_of_month = target_date.day
        # Create a sine-like pattern based on day of month
        # Peak around mid-month (day 15)
        day_variation = Decimal(str(1.0 + 0.1 * abs(15 - day_of_month) / 15))
        
        # Combine factors
        date_mult = weekday_mult * day_variation
        
        return date_mult
    
    @staticmethod
    def _get_demand_supply_multiplier(target_date: date) -> Decimal:
        """
        Get price multiplier based on demand vs supply ratio.
        
        Higher demand (more buyers) or lower supply (less surplus) = higher price
        
        Returns:
            Multiplier (0.8 to 1.5)
        """
        # Get energy data for the target date
        start_datetime = timezone.make_aware(
            datetime.combine(target_date, datetime.min.time())
        )
        end_datetime = timezone.make_aware(
            datetime.combine(target_date, datetime.max.time())
        )
        
        # Calculate total surplus for the day
        daily_data = EnergyData.objects.filter(
            timestamp__gte=start_datetime,
            timestamp__lte=end_datetime
        )
        
        total_surplus = daily_data.aggregate(
            total=Sum('energy_surplus')
        )['total'] or Decimal('0')
        
        # Count active listings (supply)
        active_listings = EnergyListing.objects.filter(
            is_active=True,
            available_amount__gt=0
        ).aggregate(
            total_available=Sum('available_amount')
        )['total_available'] or Decimal('0')
        
        # Count recent energy requests (demand indicator)
        # Use recent transactions as demand proxy
        recent_transactions = EnergyListing.objects.filter(
            transactions__timestamp__gte=start_datetime,
            transactions__timestamp__lte=end_datetime
        ).count()
        
        # Calculate demand/supply ratio
        if total_surplus > 0 and active_listings > 0:
            # More surplus = lower price
            # More listings = lower price
            supply_factor = min(Decimal('1.0'), total_surplus / Decimal('100'))  # Normalize
            listing_factor = min(Decimal('1.0'), active_listings / Decimal('50'))  # Normalize
            
            # High supply = lower multiplier
            ds_multiplier = Decimal('1.2') - (supply_factor * Decimal('0.3')) - (listing_factor * Decimal('0.1'))
        else:
            # Low supply = higher price
            ds_multiplier = Decimal('1.3')
        
        # Clamp to reasonable range
        ds_multiplier = max(Decimal('0.8'), min(Decimal('1.5'), ds_multiplier))
        
        return ds_multiplier
    
    @staticmethod
    def get_price_history(days: int = 30) -> Dict:
        """
        Get price history for the last N days.
        
        Args:
            days: Number of days to retrieve
            
        Returns:
            Dictionary with date -> price mapping
        """
        history = {}
        today = timezone.now().date()
        
        for i in range(days):
            target_date = today - timedelta(days=i)
            price = PricingService.calculate_dynamic_price(target_date)
            history[target_date.isoformat()] = float(price)
        
        return history


def get_current_price() -> Decimal:
    """
    Convenience function to get current dynamic price.
    
    Returns:
        Current price per kWh in wei
    """
    return PricingService.calculate_dynamic_price()
