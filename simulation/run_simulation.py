#!/usr/bin/env python
"""
Main script to run Wattrix energy trading simulation.

Usage:
    python run_simulation.py [--days DAYS] [--houses NUM_HOUSES] [--output OUTPUT_FILE]

Weather mode: set USE_REAL_WEATHER=true to use NASA POWER + Open-Meteo; otherwise synthetic.
Optional: WATTRIX_DEFAULT_LATITUDE, WATTRIX_DEFAULT_LONGITUDE for location.
"""
import argparse
import logging
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent))

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from scenarios.house_profiles import create_house_profiles, create_house_from_profile
from engines.weather_generator import WeatherGenerator
from engines.simulation_engine import SimulationEngine

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def main():
    """Main simulation function."""
    parser = argparse.ArgumentParser(description='Run Wattrix energy trading simulation')
    parser.add_argument(
        '--days',
        type=int,
        default=30,
        help='Number of days to simulate (default: 30)'
    )
    parser.add_argument(
        '--houses',
        type=int,
        default=8,
        help='Number of houses to simulate (default: 8, max: 8)'
    )
    parser.add_argument(
        '--output',
        type=str,
        default='outputs/results/simulation_output.json',
        help='Output JSON file path (default: outputs/results/simulation_output.json)'
    )
    parser.add_argument(
        '--start-date',
        type=str,
        default=None,
        help='Start date (YYYY-MM-DD format, default: today)'
    )
    parser.add_argument(
        '--format-backend',
        action='store_true',
        help='Format output for backend ingestion'
    )
    parser.add_argument(
        '--persist-to-backend',
        action='store_true',
        default=True,
        help='Persist simulation data to backend database (default: True)'
    )
    parser.add_argument(
        '--no-persist-to-backend',
        action='store_false',
        dest='persist_to_backend',
        help='Disable persisting simulation data to backend'
    )
    parser.add_argument(
        '--auto-create-listings',
        action='store_true',
        default=True,
        help='Automatically create listings for prosumers with surplus (default: True)'
    )
    parser.add_argument(
        '--lat',
        type=float,
        default=None,
        help='Default latitude for weather (default: from WATTRIX_DEFAULT_LATITUDE or 9.5916)'
    )
    parser.add_argument(
        '--lon',
        type=float,
        default=None,
        help='Default longitude for weather (default: from WATTRIX_DEFAULT_LONGITUDE or 76.5222)'
    )
    
    args = parser.parse_args()
    
    # Set up Django environment first to get prosumers
    import django
    import sys
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.config.settings.development')
    
    # We need to ensure backend path is in sys.path
    backend_path = Path(__file__).parent.parent / 'backend'
    if str(backend_path) not in sys.path:
        sys.path.insert(0, str(backend_path.parent))
    
    django.setup()
    
    from backend.apps.energy_trading.models import Prosumer
    from simulation.scenarios.house_profiles import create_houses_for_prosumers
    
    # Fetch active prosumers
    prosumers_qs = Prosumer.objects.filter(is_active=True).order_by('id')
    prosumer_list = list(prosumers_qs.values('id', 'house_address'))
    
    if not prosumer_list:
        logger.error("No active prosumers found in the database. Please create users first.")
        return
        
    logger.info(f"Found {len(prosumer_list)} active prosumers in the database.")
    
    # Generate SmartHouse instances based on DB prosumers
    houses = create_houses_for_prosumers(prosumer_list)
    num_houses = len(houses)
    
    logger.info("House profiles created:")
    for house in houses:
        logger.info(f"  House {house.house_id}: {house.house_address}")
        logger.info(f"    Solar: {house.solar_panel.capacity_kw} kW")
        logger.info(f"    Battery: {house.battery_capacity_kwh} kWh")
    
    # Create weather generator
    logger.info("Initializing weather generator...")
    weather_generator = WeatherGenerator(
        location_latitude=9.5916,
        base_temperature=27.0,
        temperature_amplitude=4.0,
        cloud_probability=0.3
    )
    
    # Set up simulation dates
    if args.start_date:
        start_date = datetime.strptime(args.start_date, '%Y-%m-%d')
    else:
        start_date = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    
    end_date = start_date + timedelta(days=args.days)
    
    # Default location (env or args or built-in)
    default_lat = args.lat
    if default_lat is None and os.environ.get('WATTRIX_DEFAULT_LATITUDE'):
        try:
            default_lat = float(os.environ['WATTRIX_DEFAULT_LATITUDE'])
        except ValueError:
            pass
    if default_lat is None:
        default_lat = 9.5916
    default_lon = args.lon
    if default_lon is None and os.environ.get('WATTRIX_DEFAULT_LONGITUDE'):
        try:
            default_lon = float(os.environ['WATTRIX_DEFAULT_LONGITUDE'])
        except ValueError:
            pass
    if default_lon is None:
        default_lon = 76.5222

    use_real = os.environ.get('USE_REAL_WEATHER', 'false').strip().lower() in ('true', '1', 'yes')
    logger.info(f"Weather mode: {'real (NASA POWER + Open-Meteo)' if use_real else 'synthetic'}")

    # Create simulation engine
    logger.info(f"Initializing simulation engine...")
    logger.info(f"  Start date: {start_date.strftime('%Y-%m-%d')}")
    logger.info(f"  End date: {end_date.strftime('%Y-%m-%d')}")
    logger.info(f"  Duration: {args.days} days")
    logger.info(f"  Location: ({default_lat}, {default_lon})")
    
    engine = SimulationEngine(
        houses=houses,
        weather_generator=weather_generator,
        start_date=start_date,
        end_date=end_date,
        timestep_hours=1,
        default_latitude=default_lat,
        default_longitude=default_lon
    )
    
    # Run simulation
    logger.info("Running simulation...")
    simulation_data = engine.run_simulation()
    
    # Get statistics
    logger.info("Calculating statistics...")
    statistics = engine.get_statistics()
    
    # Print summary statistics
    logger.info("\n" + "=" * 60)
    logger.info("Simulation Summary")
    logger.info("=" * 60)
    logger.info(f"Total records generated: {len(simulation_data)}")
    logger.info(f"\nOverall Statistics:")
    overall = statistics['overall_statistics']
    logger.info(f"  Total Generation: {overall['total_generated_kwh']:.2f} kWh")
    logger.info(f"  Total Consumption: {overall['total_consumed_kwh']:.2f} kWh")
    logger.info(f"  Total Exported: {overall['total_exported_kwh']:.2f} kWh")
    logger.info(f"  Total Imported: {overall['total_imported_kwh']:.2f} kWh")
    logger.info(f"  Net Export: {overall['net_export_kwh']:.2f} kWh")
    logger.info(f"  Avg Daily Generation: {overall['average_daily_generation']:.2f} kWh")
    logger.info(f"  Avg Daily Consumption: {overall['average_daily_consumption']:.2f} kWh")
    
    # Export to JSON
    logger.info(f"\nExporting data to {args.output}...")
    engine.export_to_json(args.output, format_for_backend=args.format_backend)
    
    # Persist to backend if requested
    if args.persist_to_backend:
        logger.info("\nPersisting data to backend database...")
        try:
            # Import persistence service
            import sys
            backend_path = Path(__file__).parent.parent / 'backend'
            if str(backend_path) not in sys.path:
                sys.path.insert(0, str(backend_path.parent))
            
            from backend.services.simulation_persistence import persist_simulation_data
            
            # Format data for backend
            formatted_data = []
            for entry in simulation_data:
                # pass all fields from engine output to persistence layer
                formatted_entry = entry.copy()
                formatted_entry['prosumer_id'] = entry['house_id']
                formatted_data.append(formatted_entry)
            
            # Persist data
            persist_stats = persist_simulation_data(
                formatted_data,
                create_prosumers=True,
                auto_create_listings=args.auto_create_listings
            )
            
            logger.info(f"Persistence complete:")
            logger.info(f"  Processed: {persist_stats['processed']}")
            logger.info(f"  Created: {persist_stats['created']}")
            logger.info(f"  Updated: {persist_stats['updated']}")
            logger.info(f"  Listings created: {persist_stats['listings_created']}")
            if persist_stats['errors'] > 0:
                logger.warning(f"  Errors: {persist_stats['errors']}")
        except Exception as e:
            logger.error(f"Error persisting to backend: {e}", exc_info=True)
            logger.warning("Continuing without backend persistence...")
    
    # Save statistics
    stats_output = Path(args.output).parent / 'simulation_statistics.json'
    import json
    with open(stats_output, 'w') as f:
        json.dump(statistics, f, indent=2)
    logger.info(f"Statistics saved to {stats_output}")
    
    logger.info("\n" + "=" * 60)
    logger.info("Simulation completed successfully!")
    logger.info("=" * 60)


if __name__ == '__main__':
    main()

