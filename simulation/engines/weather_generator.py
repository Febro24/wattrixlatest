"""
Weather data generator for simulation.

Generates realistic weather patterns including solar radiation, temperature, and cloud coverage.
"""
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import logging

logger = logging.getLogger(__name__)


class WeatherGenerator:
    """
    Generates weather data for simulation.
    
    Creates realistic patterns for:
    - Solar radiation (daily and seasonal patterns)
    - Temperature (daily and seasonal patterns)
    - Cloud coverage (stochastic)
    """
    
    def __init__(
        self,
        location_latitude: float = 9.5916,  # Default: Kottayam, Kerala
        base_temperature: float = 27.0,  # Annual average temperature
        temperature_amplitude: float = 4.0,  # Seasonal variation
        cloud_probability: float = 0.3  # Probability of cloudy conditions
    ):
        """
        Initialize weather generator.
        
        Args:
            location_latitude: Latitude of location (affects solar patterns)
            base_temperature: Annual average temperature in Celsius
            temperature_amplitude: Seasonal temperature variation
            cloud_probability: Probability of cloudy conditions (0-1)
        """
        self.location_latitude = location_latitude
        self.base_temperature = base_temperature
        self.temperature_amplitude = temperature_amplitude
        self.cloud_probability = cloud_probability
        
        # Initialize state for cloud coverage (persistence)
        self.current_cloud_state = 0.0
    
    def generate_weather(
        self,
        timestamp: datetime,
        random_seed: Optional[int] = None
    ) -> Dict:
        """
        Generate weather data for a given timestamp.
        
        Args:
            timestamp: Current timestamp
            random_seed: Optional random seed for reproducibility
            
        Returns:
            Dictionary with weather data
        """
        if random_seed is not None:
            np.random.seed(random_seed)
        
        # Generate solar radiation
        solar_radiation = self._generate_solar_radiation(timestamp)
        
        # Generate temperature
        temperature = self._generate_temperature(timestamp)
        
        # Generate cloud coverage
        cloud_coverage = self._generate_cloud_coverage()
        
        # Adjust solar radiation based on cloud coverage
        solar_radiation *= (1.0 - cloud_coverage * 0.7)
        
        return {
            'timestamp': timestamp.isoformat(),
            'solar_radiation': round(solar_radiation, 2),  # W/m²
            'temperature': round(temperature, 2),  # Celsius
            'cloud_coverage': round(cloud_coverage, 3)  # 0-1
        }
    
    def _generate_solar_radiation(self, timestamp: datetime) -> float:
        """
        Generate solar radiation based on time of day and season.
        
        Typical clear-sky values:
        - Peak at noon: ~1000 W/m²
        - Zero at night: 0 W/m²
        - Seasonal variation: higher in summer
        
        Args:
            timestamp: Current timestamp
            
        Returns:
            Solar radiation in W/m²
        """
        hour = timestamp.hour
        day_of_year = timestamp.timetuple().tm_yday
        
        # Time of day factor (peak at noon)
        if 6 <= hour <= 18:
            # Bell curve centered at noon
            peak_hour = 12
            width = 6
            time_factor = np.exp(-0.5 * ((hour - peak_hour) / width) ** 2)
        else:
            time_factor = 0.0
        
        # Seasonal factor (higher in summer, lower in winter)
        # Day 172 (June 21) is typically summer solstice (northern hemisphere)
        seasonal_factor = 0.7 + 0.3 * np.cos(2 * np.pi * (day_of_year - 172) / 365)
        
        # Base peak radiation (clear sky at noon)
        peak_radiation = 1000.0  # W/m²
        
        # Add some random variation (±10%)
        variation = np.random.uniform(0.9, 1.1)
        
        return peak_radiation * time_factor * seasonal_factor * variation
    
    def _generate_temperature(self, timestamp: datetime) -> float:
        """
        Generate temperature based on time of day and season.
        
        Typical patterns:
        - Coolest at dawn (6 AM)
        - Warmest in afternoon (2-3 PM)
        - Seasonal variation
        
        Args:
            timestamp: Current timestamp
            
        Returns:
            Temperature in Celsius
        """
        hour = timestamp.hour
        day_of_year = timestamp.timetuple().tm_yday
        
        # Daily cycle (coolest at dawn, warmest in afternoon)
        if 6 <= hour <= 18:
            # Temperature peaks around 2-3 PM
            peak_hour = 14.5
            daily_variation = 8.0 * np.cos(2 * np.pi * (hour - peak_hour) / 24)
        else:
            # Nighttime: cooler
            daily_variation = -5.0
        
        # Seasonal variation (warmer in summer)
        seasonal_variation = self.temperature_amplitude * np.cos(
            2 * np.pi * (day_of_year - 172) / 365
        )
        
        # Random variation (±2°C)
        random_variation = np.random.uniform(-2.0, 2.0)
        
        temperature = (
            self.base_temperature +
            seasonal_variation +
            daily_variation +
            random_variation
        )
        
        return temperature
    
    def _generate_cloud_coverage(self) -> float:
        """
        Generate cloud coverage with persistence (clouds don't change instantly).
        
        Returns:
            Cloud coverage (0-1, where 0 = clear, 1 = overcast)
        """
        # Cloud coverage has persistence (current state influences next state)
        # Random walk with mean reversion
        
        if np.random.random() < self.cloud_probability:
            # Move toward cloudy
            self.current_cloud_state += np.random.uniform(0.0, 0.3)
        else:
            # Move toward clear
            self.current_cloud_state -= np.random.uniform(0.0, 0.2)
        
        # Clip to [0, 1]
        self.current_cloud_state = np.clip(self.current_cloud_state, 0.0, 1.0)
        
        return self.current_cloud_state

