"""
Service for ingesting simulation data into the backend database.

Handles importing JSON data from the simulation module into Django models.
"""
import json
import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, List
from django.db import transaction
from django.db.models import Sum
from django.utils import timezone

from backend.apps.energy_trading.models import Prosumer, EnergyData

logger = logging.getLogger(__name__)


class SimulationDataIngester:
    """
    Ingests simulation data into the backend database.
    """
    
    def __init__(self):
        self.stats = {
            'processed': 0,
            'created': 0,
            'updated': 0,
            'errors': 0,
            'skipped': 0,
        }
    
    def ingest_from_json(self, json_file_path: str, create_prosumers: bool = False):
        """
        Ingest simulation data from JSON file.
        
        Args:
            json_file_path: Path to simulation JSON output file
            create_prosumers: If True, create Prosumer records if they don't exist
        """
        logger.info(f"Starting ingestion from {json_file_path}")
        
        # Load JSON data
        with open(json_file_path, 'r') as f:
            data = json.load(f)
        
        metadata = data.get('simulation_metadata', {})
        energy_data = data.get('energy_data', [])
        
        logger.info(f"Found {len(energy_data)} energy data records")
        
        # Process in batches for better performance
        batch_size = 100
        with transaction.atomic():
            for i in range(0, len(energy_data), batch_size):
                batch = energy_data[i:i + batch_size]
                self._process_batch(batch, create_prosumers)
        
        logger.info(f"Ingestion complete. Stats: {self.stats}")
        return self.stats
    
    def _process_batch(self, batch: List[Dict], create_prosumers: bool):
        """Process a batch of energy data records."""
        for record in batch:
            try:
                self._process_record(record, create_prosumers)
                self.stats['processed'] += 1
            except Exception as e:
                logger.error(f"Error processing record {record}: {e}")
                self.stats['errors'] += 1
    
    def _process_record(self, record: Dict, create_prosumers: bool):
        """
        Process a single energy data record.
        
        Args:
            record: Dictionary with energy data
            create_prosumers: Whether to create prosumers if missing
        """
        prosumer_id = record.get('prosumer_id')
        if not prosumer_id:
            self.stats['skipped'] += 1
            return
        
        # Get or create prosumer
        try:
            prosumer = Prosumer.objects.get(id=prosumer_id)
        except Prosumer.DoesNotExist:
            if create_prosumers:
                # Create placeholder prosumer (should have user linked in production)
                prosumer = Prosumer.objects.create(
                    id=prosumer_id,
                    house_address=f"Simulated House {prosumer_id}",
                    is_active=True
                )
                logger.info(f"Created prosumer {prosumer_id}")
            else:
                logger.warning(f"Prosumer {prosumer_id} not found, skipping record")
                self.stats['skipped'] += 1
                return
        
        # Parse timestamp
        timestamp_str = record.get('timestamp')
        if not timestamp_str:
            self.stats['skipped'] += 1
            return
        
        try:
            timestamp = datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))
            if timezone.is_naive(timestamp):
                timestamp = timezone.make_aware(timestamp)
        except (ValueError, AttributeError) as e:
            logger.error(f"Invalid timestamp format: {timestamp_str}, error: {e}")
            self.stats['skipped'] += 1
            return
        
        # Get or create energy data record
        energy_data, created = EnergyData.objects.get_or_create(
            prosumer=prosumer,
            timestamp=timestamp,
            defaults={
                'energy_generated': record.get('energy_generated', 0),
                'energy_consumed': record.get('energy_consumed', 0),
                'energy_surplus': record.get('energy_surplus', 0),
            }
        )
        
        if created:
            self.stats['created'] += 1
        else:
            # Update existing record
            energy_data.energy_generated = record.get('energy_generated', 0)
            energy_data.energy_consumed = record.get('energy_consumed', 0)
            energy_data.energy_surplus = record.get('energy_surplus', 0)
            energy_data.save()
            self.stats['updated'] += 1
        
        # Update prosumer totals
        self._update_prosumer_totals(prosumer)
    
    def _update_prosumer_totals(self, prosumer: Prosumer):
        """Update prosumer total statistics."""
        totals = EnergyData.objects.filter(prosumer=prosumer).aggregate(
            total_gen=Sum('energy_generated'),
            total_cons=Sum('energy_consumed')
        )
        
        prosumer.total_energy_generated = totals['total_gen'] or 0
        prosumer.total_energy_consumed = totals['total_cons'] or 0
        prosumer.save(update_fields=['total_energy_generated', 'total_energy_consumed'])


def ingest_simulation_data(json_file_path: str, create_prosumers: bool = False):
    """
    Convenience function to ingest simulation data.
    
    Args:
        json_file_path: Path to simulation JSON file
        create_prosumers: Create prosumers if they don't exist
        
    Returns:
        Dictionary with ingestion statistics
    """
    ingester = SimulationDataIngester()
    return ingester.ingest_from_json(json_file_path, create_prosumers)

