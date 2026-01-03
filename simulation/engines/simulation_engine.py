"""
Main simulation engine for Wattrix energy trading system.

Coordinates house simulations, weather generation, and data collection.
"""
import numpy as np
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import json
import logging
from pathlib import Path

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from models.house import SmartHouse
from engines.weather_generator import WeatherGenerator

logger = logging.getLogger(__name__)


class SimulationEngine:
    """
    Main simulation engine for running energy trading simulations.
    """
    
    def __init__(
        self,
        houses: List[SmartHouse],
        weather_generator: Optional[WeatherGenerator] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        timestep_hours: int = 1
    ):
        """
        Initialize simulation engine.
        
        Args:
            houses: List of SmartHouse instances to simulate
            weather_generator: WeatherGenerator instance (creates default if None)
            start_date: Simulation start date (default: today)
            end_date: Simulation end date (default: 30 days from start)
            timestep_hours: Time step in hours (default: 1)
        """
        self.houses = houses
        self.weather_generator = weather_generator or WeatherGenerator()
        self.timestep_hours = timestep_hours
        
        # Set default dates if not provided
        if start_date is None:
            start_date = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        if end_date is None:
            end_date = start_date + timedelta(days=30)
        
        self.start_date = start_date
        self.end_date = end_date
        
        # Simulation data storage
        self.simulation_data = []
        
    def run_simulation(self, save_intermediate: bool = False) -> List[Dict]:
        """
        Run the complete simulation.
        
        Args:
            save_intermediate: Whether to save data after each timestep
            
        Returns:
            List of all simulation data points
        """
        logger.info(f"Starting simulation from {self.start_date} to {self.end_date}")
        logger.info(f"Simulating {len(self.houses)} houses")
        
        self.simulation_data = []
        current_date = self.start_date
        timestep_count = 0
        
        while current_date < self.end_date:
            timestep_count += 1
            
            # Generate weather for this timestep
            weather = self.weather_generator.generate_weather(current_date)
            
            # Simulate each house
            for house in self.houses:
                # Determine occupancy (random, but higher probability during day)
                occupancy = self._determine_occupancy(current_date)
                
                # Run house simulation
                house_data = house.simulate_timestep(
                    timestamp=current_date,
                    solar_radiation=weather['solar_radiation'],
                    temperature=weather['temperature'],
                    cloud_coverage=weather['cloud_coverage'],
                    occupancy=occupancy
                )
                
                # Add weather data to house data
                house_data.update({
                    'temperature': weather['temperature'],
                    'solar_radiation': weather['solar_radiation'],
                    'cloud_coverage': weather['cloud_coverage']
                })
                
                self.simulation_data.append(house_data)
            
            # Advance time
            current_date += timedelta(hours=self.timestep_hours)
            
            # Log progress
            if timestep_count % 24 == 0:
                logger.info(f"Completed {timestep_count} timesteps ({timestep_count // 24} days)")
        
        logger.info(f"Simulation completed. Generated {len(self.simulation_data)} data points")
        
        return self.simulation_data
    
    def _determine_occupancy(self, timestamp: datetime) -> bool:
        """
        Determine if house is occupied based on time patterns.
        
        Args:
            timestamp: Current timestamp
            
        Returns:
            True if occupied, False otherwise
        """
        hour = timestamp.hour
        day_of_week = timestamp.weekday()
        
        # Higher probability during evening and weekends
        if day_of_week >= 5:  # Weekend
            base_probability = 0.8
        else:  # Weekday
            if 18 <= hour <= 22:  # Evening
                base_probability = 0.9
            elif 8 <= hour <= 17:  # Daytime (work hours)
                base_probability = 0.3
            else:  # Night/morning
                base_probability = 0.7
        
        return np.random.random() < base_probability
    
    def export_to_json(
        self,
        output_path: str,
        format_for_backend: bool = True
    ):
        """
        Export simulation data to JSON file.
        
        Args:
            output_path: Path to output JSON file
            format_for_backend: If True, formats data for backend ingestion
        """
        if not self.simulation_data:
            raise ValueError("No simulation data. Run simulation first.")
        
        if format_for_backend:
            # Format for backend API ingestion
            formatted_data = []
            for entry in self.simulation_data:
                formatted_entry = {
                    'prosumer_id': entry['house_id'],
                    'timestamp': entry['timestamp'],
                    'energy_generated': entry['energy_generated'],
                    'energy_consumed': entry['energy_consumed'],
                    'energy_surplus': entry['energy_surplus'],
                    # Optional: include additional data
                    'temperature': entry.get('temperature'),
                    'solar_radiation': entry.get('solar_radiation'),
                }
                formatted_data.append(formatted_entry)
            
            output_data = {
                'simulation_metadata': {
                    'start_date': self.start_date.isoformat(),
                    'end_date': self.end_date.isoformat(),
                    'num_houses': len(self.houses),
                    'timestep_hours': self.timestep_hours,
                    'total_records': len(formatted_data)
                },
                'energy_data': formatted_data
            }
        else:
            # Raw simulation data
            output_data = {
                'simulation_metadata': {
                    'start_date': self.start_date.isoformat(),
                    'end_date': self.end_date.isoformat(),
                    'num_houses': len(self.houses),
                    'timestep_hours': self.timestep_hours,
                    'total_records': len(self.simulation_data)
                },
                'simulation_data': self.simulation_data
            }
        
        # Write to file
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_file, 'w') as f:
            json.dump(output_data, f, indent=2)
        
        logger.info(f"Simulation data exported to {output_path}")
    
    def get_statistics(self) -> Dict:
        """
        Get aggregate statistics from simulation.
        
        Returns:
            Dictionary with statistics
        """
        if not self.simulation_data:
            return {}
        
        # Aggregate by house
        house_stats = {}
        for house in self.houses:
            house_stats[house.house_id] = house.get_statistics()
        
        # Overall statistics
        total_generated = sum(d['energy_generated'] for d in self.simulation_data)
        total_consumed = sum(d['energy_consumed'] for d in self.simulation_data)
        total_exported = sum(d.get('exported_to_grid', 0) for d in self.simulation_data)
        total_imported = sum(d.get('imported_from_grid', 0) for d in self.simulation_data)
        
        return {
            'simulation_period': {
                'start': self.start_date.isoformat(),
                'end': self.end_date.isoformat(),
                'duration_days': (self.end_date - self.start_date).days
            },
            'overall_statistics': {
                'total_generated_kwh': round(total_generated, 3),
                'total_consumed_kwh': round(total_consumed, 3),
                'total_exported_kwh': round(total_exported, 3),
                'total_imported_kwh': round(total_imported, 3),
                'net_export_kwh': round(total_exported - total_imported, 3),
                'average_daily_generation': round(total_generated / max((self.end_date - self.start_date).days, 1), 3),
                'average_daily_consumption': round(total_consumed / max((self.end_date - self.start_date).days, 1), 3)
            },
            'house_statistics': house_stats
        }

