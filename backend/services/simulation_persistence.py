"""
Service for automatically persisting simulation data to the backend database.

This service connects the simulation engine to the backend, automatically
ingesting simulation results as they are generated.
"""
import logging
import os
import django
from pathlib import Path

# Setup Django environment
BASE_DIR = Path(__file__).resolve().parent.parent.parent
if str(BASE_DIR) not in os.sys.path:
    os.sys.path.insert(0, str(BASE_DIR))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.config.settings.development')
django.setup()

from django.db import transaction as db_transaction
from django.utils import timezone
from datetime import datetime
from decimal import Decimal
from typing import Dict, List

from backend.apps.energy_trading.models import Prosumer, EnergyData, EnergyListing, Wallet
from django.contrib.auth.models import User

logger = logging.getLogger(__name__)


class SimulationPersistenceService:
    """
    Service for persisting simulation data to the database.
    """
    
    @staticmethod
    @db_transaction.atomic
    def persist_simulation_data(
        simulation_data: List[Dict],
        create_prosumers: bool = True,
        auto_create_listings: bool = True
    ) -> Dict:
        """
        Persist simulation data to the database.
        
        Args:
            simulation_data: List of simulation data records
            create_prosumers: Create prosumers if they don't exist
            auto_create_listings: Automatically create listings for prosumers with surplus
            
        Returns:
            Dictionary with persistence statistics
        """
        stats = {
            'processed': 0,
            'created': 0,
            'updated': 0,
            'errors': 0,
            'listings_created': 0,
        }
        
        for record in simulation_data:
            try:
                SimulationPersistenceService._process_record(
                    record, create_prosumers, auto_create_listings, stats
                )
                stats['processed'] += 1
            except Exception as e:
                logger.error(f"Error processing record {record}: {e}", exc_info=True)
                stats['errors'] += 1
        
        return stats
    
    @staticmethod
    def _process_record(
        record: Dict,
        create_prosumers: bool,
        auto_create_listings: bool,
        stats: Dict
    ):
        """Process a single simulation record."""
        prosumer_id = record.get('house_id') or record.get('prosumer_id')
        if not prosumer_id:
            stats['errors'] += 1
            return
        
        # Get or create prosumer
        try:
            prosumer = Prosumer.objects.get(id=prosumer_id)
        except Prosumer.DoesNotExist:
            if create_prosumers:
                # Try to find or create a user for this prosumer
                username = f"prosumer_{prosumer_id}"
                user, _ = User.objects.get_or_create(
                    username=username,
                    defaults={
                        'email': f"{username}@wattrix.local",
                        'first_name': f"Prosumer",
                        'last_name': str(prosumer_id),
                    }
                )
                
                prosumer = Prosumer.objects.create(
                    id=prosumer_id,
                    user=user,
                    house_address=record.get('house_address', f"Simulated House {prosumer_id}"),
                    is_active=True
                )
                # Create wallet for new user (required for token-based trading)
                Wallet.objects.get_or_create(
                    user=user,
                    defaults={'token_balance': 0.0}
                )
                logger.info(f"Created prosumer {prosumer_id} with wallet")
            else:
                logger.warning(f"Prosumer {prosumer_id} not found, skipping record")
                stats['errors'] += 1
                return
        
        from backend.apps.energy_trading.models import EnergySimulationData
        
        # Parse timestamp
        timestamp_str = record.get('timestamp')
        if not timestamp_str:
            stats['errors'] += 1
            return
        
        try:
            if isinstance(timestamp_str, str):
                timestamp = datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))
            else:
                timestamp = timestamp_str
            
            if timezone.is_naive(timestamp):
                timestamp = timezone.make_aware(timestamp)
        except (ValueError, AttributeError) as e:
            logger.error(f"Invalid timestamp format: {timestamp_str}, error: {e}")
            stats['errors'] += 1
            return
        
        # Get or create energy simulation data record
        energy_generated = Decimal(str(record.get('energy_generated', 0)))
        energy_consumed = Decimal(str(record.get('energy_consumed', 0)))
        energy_surplus = Decimal(str(record.get('energy_surplus', 0)))
        
        sim_data, created = EnergySimulationData.objects.update_or_create(
            prosumer=prosumer,
            timestamp=timestamp,
            defaults={
                'energy_generated': energy_generated,
                'energy_consumed': energy_consumed,
                'energy_surplus': energy_surplus,
                'exported_to_grid': Decimal(str(record.get('exported_to_grid', 0))),
                'imported_from_grid': Decimal(str(record.get('imported_from_grid', 0))),
                'battery_soc': Decimal(str(record.get('battery_soc', 0))),
                'battery_charged': Decimal(str(record.get('battery_charged', 0))),
                'battery_discharged': Decimal(str(record.get('battery_discharged', 0))),
                'solar_radiation': Decimal(str(record.get('solar_radiation', 0))) if record.get('solar_radiation') is not None else None,
                'temperature': Decimal(str(record.get('temperature', 0))) if record.get('temperature') is not None else None,
                'cloud_coverage': Decimal(str(record.get('cloud_coverage', 0))) if record.get('cloud_coverage') is not None else None,
            }
        )
        
        # Keep old EnergyData for legacy compatibility if needed
        energy_data, legacy_created = EnergyData.objects.update_or_create(
            prosumer=prosumer,
            timestamp=timestamp,
            defaults={
                'energy_generated': energy_generated,
                'energy_consumed': energy_consumed,
                'energy_surplus': energy_surplus,
            }
        )
        
        if created:
            stats['created'] += 1
        else:
            stats['updated'] += 1
        
        # Update prosumer totals
        SimulationPersistenceService._update_prosumer_totals(prosumer)
        
        # Auto-create listing if prosumer has surplus and auto_create_listings is enabled
        if auto_create_listings and energy_surplus > 0:
            SimulationPersistenceService._create_or_update_listing(
                prosumer, energy_surplus, stats
            )
    
    @staticmethod
    def _update_prosumer_totals(prosumer: Prosumer):
        """Update prosumer total statistics."""
        from django.db.models import Sum
        from backend.apps.energy_trading.models import Transaction, EnergyData
        
        totals = EnergyData.objects.filter(prosumer=prosumer).aggregate(
            total_gen=Sum('energy_generated'),
            total_cons=Sum('energy_consumed')
        )
        
        # Aggregate transactions
        trading_totals = {
            'total_sold': Transaction.objects.filter(seller=prosumer).aggregate(s=Sum('energy_amount'))['s'] or Decimal('0'),
            'total_bought': Transaction.objects.filter(buyer=prosumer).aggregate(s=Sum('energy_amount'))['s'] or Decimal('0'),
        }
        
        prosumer.total_energy_generated = totals['total_gen'] or Decimal('0')
        prosumer.total_energy_consumed = totals['total_cons'] or Decimal('0')
        prosumer.total_energy_sold = trading_totals['total_sold']
        prosumer.total_energy_bought = trading_totals['total_bought']
        
        prosumer.save(update_fields=[
            'total_energy_generated', 'total_energy_consumed', 
            'total_energy_sold', 'total_energy_bought'
        ])
    
    @staticmethod
    def _create_or_update_listing(prosumer: Prosumer, surplus: Decimal, stats: Dict):
        """
        Create or update energy listing for prosumer with surplus.
        
        NOTE: If multiple active listings exist, we update the most recent one
        and deactivate older ones to prevent MultipleObjectsReturned errors.
        """
        # Default price: 1000000000000000 wei per kWh (0.001 ETH)
        default_price = Decimal('1000000000000000')
        
        # Get the most recent active listing (if any)
        # If multiple exist, we'll update the most recent and deactivate others
        active_listings = EnergyListing.objects.filter(
            prosumer=prosumer,
            is_active=True
        ).order_by('-created_at')
        
        if active_listings.exists():
            # Update the most recent active listing
            listing = active_listings.first()
            
            # Deactivate older active listings (keep only the most recent)
            if active_listings.count() > 1:
                active_listings.exclude(id=listing.id).update(is_active=False)
            
            # Update available amount to match current surplus
            listing.available_amount = surplus
            listing.energy_amount = max(listing.energy_amount, surplus)
            listing.save(update_fields=['available_amount', 'energy_amount'])
        else:
            # We skip automatic active listing creation to enforce blockchain validation.
            logger.debug(f"Skipping auto-listing creation for prosumer {prosumer.id} as listings must originate on-chain.")


def persist_simulation_data(
    simulation_data: List[Dict],
    create_prosumers: bool = True,
    auto_create_listings: bool = True
) -> Dict:
    """
    Convenience function to persist simulation data.
    
    Args:
        simulation_data: List of simulation data records
        create_prosumers: Create prosumers if they don't exist
        auto_create_listings: Automatically create listings for prosumers with surplus
        
    Returns:
        Dictionary with persistence statistics
    """
    service = SimulationPersistenceService()
    return service.persist_simulation_data(
        simulation_data, create_prosumers, auto_create_listings
    )
