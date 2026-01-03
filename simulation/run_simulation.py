#!/usr/bin/env python
"""
Main script to run Wattrix energy trading simulation.

Usage:
    python run_simulation.py [--days DAYS] [--houses NUM_HOUSES] [--output OUTPUT_FILE]
"""
import argparse
import logging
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
    
    args = parser.parse_args()
    
    # Validate number of houses
    max_houses = 8
    num_houses = min(args.houses, max_houses)
    if args.houses > max_houses:
        logger.warning(f"Requested {args.houses} houses, but only {max_houses} profiles available. Using {num_houses} houses.")
    
    logger.info("=" * 60)
    logger.info("Wattrix Energy Trading Simulation")
    logger.info("=" * 60)
    
    # Create house profiles
    logger.info(f"Creating {num_houses} house profiles...")
    profiles = create_house_profiles()[:num_houses]
    houses = [create_house_from_profile(profile) for profile in profiles]
    
    logger.info("House profiles created:")
    for house in houses:
        logger.info(f"  House {house.house_id}: {house.house_address}")
        logger.info(f"    Solar: {house.solar_panel.capacity_kw} kW")
        logger.info(f"    Battery: {house.battery_capacity_kwh} kWh")
    
    # Create weather generator
    logger.info("Initializing weather generator...")
    weather_generator = WeatherGenerator(
        location_latitude=40.0,
        base_temperature=15.0,
        temperature_amplitude=10.0,
        cloud_probability=0.3
    )
    
    # Set up simulation dates
    if args.start_date:
        start_date = datetime.strptime(args.start_date, '%Y-%m-%d')
    else:
        start_date = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    
    end_date = start_date + timedelta(days=args.days)
    
    # Create simulation engine
    logger.info(f"Initializing simulation engine...")
    logger.info(f"  Start date: {start_date.strftime('%Y-%m-%d')}")
    logger.info(f"  End date: {end_date.strftime('%Y-%m-%d')}")
    logger.info(f"  Duration: {args.days} days")
    
    engine = SimulationEngine(
        houses=houses,
        weather_generator=weather_generator,
        start_date=start_date,
        end_date=end_date,
        timestep_hours=1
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

