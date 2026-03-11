"""
House model for energy simulation.

Represents a smart house with solar panels, consumption patterns, and energy storage.
"""
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import logging

logger = logging.getLogger(__name__)


class SolarPanel:
    """
    Models a solar panel system with variable energy generation.
    """
    
    def __init__(
        self,
        capacity_kw: float = 5.0,
        efficiency: float = 0.18,
        tilt_angle: float = 30.0,
        azimuth: float = 180.0,  # South-facing
        degradation_rate: float = 0.005  # 0.5% per year
    ):
        """
        Initialize solar panel system.
        
        Args:
            capacity_kw: Installed capacity in kW
            efficiency: Panel efficiency (0-1)
            tilt_angle: Panel tilt angle in degrees
            azimuth: Panel azimuth angle (180 = south)
            degradation_rate: Annual degradation rate
        """
        self.capacity_kw = capacity_kw
        self.efficiency = efficiency
        self.tilt_angle = tilt_angle
        self.azimuth = azimuth
        self.degradation_rate = degradation_rate
        self.age_years = 0
    
    def calculate_generation(
        self,
        timestamp: datetime,
        solar_radiation: float,
        temperature: float,
        cloud_coverage: float = 0.0
    ) -> float:
        """
        Calculate solar energy generation for a given timestamp.
        
        Formula accounts for:
        - Solar radiation
        - Panel efficiency and capacity
        - Temperature effects (efficiency decreases with heat)
        - Cloud coverage
        - Time of day (solar angle)
        - Panel degradation
        
        Args:
            timestamp: Current timestamp
            solar_radiation: Solar radiation in W/m²
            temperature: Ambient temperature in Celsius
            cloud_coverage: Cloud coverage (0-1, where 0 = clear, 1 = overcast)
            
        Returns:
            Energy generated in kWh
        """
        hour = timestamp.hour
        day_of_year = timestamp.timetuple().tm_yday
        
        # Calculate solar angle (simplified)
        # Peak generation around noon, zero at night
        solar_angle_factor = self._calculate_solar_angle_factor(hour, day_of_year)
        
        # Temperature coefficient (efficiency decreases ~0.4% per °C above 25°C)
        temp_coefficient = 1.0 - 0.004 * max(0, temperature - 25.0)
        
        # Cloud coverage reduces generation
        cloud_factor = 1.0 - (cloud_coverage * 0.7)  # Up to 70% reduction in overcast
        
        # Age degradation
        age_factor = 1.0 - (self.age_years * self.degradation_rate)
        
        # Convert solar radiation from W/m² to kWh
        # Assuming 1 m² panel area, adjust based on capacity
        # Typical: 1 kW capacity ≈ 5-7 m² panel area
        panel_area_m2 = self.capacity_kw * 6  # Approximate
        
        # Calculate generation
        # Solar radiation in W/m², convert to kWh: W * hours / 1000
        base_generation_kwh = (solar_radiation * panel_area_m2 * self.efficiency) / 1000
        
        # Apply factors (assuming 1-hour timestep)
        generation_kwh = (
            base_generation_kwh *
            solar_angle_factor *
            temp_coefficient *
            cloud_factor *
            age_factor
        )
        
        # Ensure non-negative
        return max(0.0, generation_kwh)
    
    def _calculate_solar_angle_factor(self, hour: int, day_of_year: int) -> float:
        """
        Calculate solar angle factor based on time of day and season.
        
        Simplified model: peak at noon, zero at night.
        
        Args:
            hour: Hour of day (0-23)
            day_of_year: Day of year (1-365)
            
        Returns:
            Factor between 0 and 1
        """
        # Simplified: bell curve centered at noon
        # Peak at noon (hour 12)
        peak_hour = 12
        width = 6  # Hours from peak to near-zero
        factor = np.exp(-0.5 * ((hour - peak_hour) / width) ** 2)
        
        # Seasonal variation (higher in summer)
        seasonal_factor = 0.8 + 0.2 * np.cos(2 * np.pi * (day_of_year - 172) / 365)
        
        return factor * seasonal_factor


class ConsumptionProfile:
    """
    Models household energy consumption patterns.
    """
    
    def __init__(
        self,
        base_load_kw: float = 0.5,
        peak_multiplier: float = 3.0,
        profile_type: str = "residential"
    ):
        """
        Initialize consumption profile.
        
        Args:
            base_load_kw: Base load (always-on devices) in kW
            peak_multiplier: Peak consumption multiplier
            profile_type: "residential", "energy_efficient", or "high_consumption"
        """
        self.base_load_kw = base_load_kw
        self.peak_multiplier = peak_multiplier
        self.profile_type = profile_type
        
        # Adjust based on profile type
        if profile_type == "energy_efficient":
            self.base_load_kw *= 0.7
            self.peak_multiplier *= 0.8
        elif profile_type == "high_consumption":
            self.base_load_kw *= 1.5
            self.peak_multiplier *= 1.3
    
    def calculate_consumption(
        self,
        timestamp: datetime,
        random_factor: float = 1.0,
        occupancy: bool = True
    ) -> float:
        """
        Calculate energy consumption for a given timestamp.
        
        Models daily patterns:
        - Higher consumption in morning (6-9 AM)
        - Lower during day (9 AM - 5 PM) if unoccupied
        - Peak in evening (5-10 PM)
        - Low at night (10 PM - 6 AM)
        
        Args:
            timestamp: Current timestamp
            random_factor: Random variation factor (0.8-1.2)
            occupancy: Whether house is occupied
            
        Returns:
            Energy consumption in kWh
        """
        hour = timestamp.hour
        day_of_week = timestamp.weekday()
        
        # Base consumption pattern (hourly multipliers)
        if hour in range(6, 9):  # Morning (6-9 AM)
            multiplier = 2.0
        elif hour in range(9, 17):  # Daytime (9 AM - 5 PM)
            multiplier = 0.8 if not occupancy else 1.2
        elif hour in range(17, 22):  # Evening (5-10 PM)
            multiplier = 2.5
        elif hour in range(22, 24) or hour in range(0, 6):  # Night (10 PM - 6 AM)
            multiplier = 0.6
        else:
            multiplier = 1.0
        
        # Weekend adjustments (higher consumption)
        if day_of_week >= 5:  # Saturday, Sunday
            multiplier *= 1.2
        
        # Seasonal adjustments (higher in summer/winter for AC/heating)
        month = timestamp.month
        if month in [12, 1, 2]:  # Winter
            multiplier *= 1.3
        elif month in [6, 7, 8]:  # Summer
            multiplier *= 1.4
        
        # Calculate consumption
        consumption_kw = self.base_load_kw * multiplier * self.peak_multiplier * random_factor
        
        # Ensure minimum base load
        consumption_kw = max(self.base_load_kw, consumption_kw)
        
        # Convert to kWh (assuming 1-hour timestep)
        return consumption_kw


class SmartHouse:
    """
    Represents a smart house with solar generation and consumption.
    """
    
    def __init__(
        self,
        house_id: int,
        house_address: str,
        solar_panel: SolarPanel,
        consumption_profile: ConsumptionProfile,
        battery_capacity_kwh: float = 0.0,  # 0 = no battery
        battery_efficiency: float = 0.9,
        owner_name: str = ""
    ):
        """
        Initialize smart house.
        
        Args:
            house_id: Unique house identifier
            house_address: Physical address
            solar_panel: SolarPanel instance
            consumption_profile: ConsumptionProfile instance
            battery_capacity_kwh: Battery storage capacity (0 = no battery)
            battery_efficiency: Battery charge/discharge efficiency
            owner_name: Name of the owner
        """
        self.house_id = house_id
        self.house_address = house_address
        self.owner_name = owner_name
        self.solar_panel = solar_panel
        self.consumption_profile = consumption_profile
        self.battery_capacity_kwh = battery_capacity_kwh
        self.battery_efficiency = battery_efficiency
        
        # Battery state
        self.battery_soc = 0.0  # State of charge (kWh)
        
        # Statistics
        self.total_generated = 0.0
        self.total_consumed = 0.0
        self.total_exported = 0.0
        self.total_imported = 0.0
    
    def simulate_timestep(
        self,
        timestamp: datetime,
        solar_radiation: float,
        temperature: float,
        cloud_coverage: float = 0.0,
        occupancy: bool = True,
        update_state: bool = True
    ) -> Dict:
        """
        Simulate one timestep (1 hour) for the house.
        
        Args:
            timestamp: Current timestamp
            solar_radiation: Solar radiation in W/m²
            temperature: Ambient temperature in Celsius
            cloud_coverage: Cloud coverage (0-1)
            occupancy: Whether house is occupied
            update_state: If True, update battery_soc and totals; if False, compute only (for read-only live view).
            
        Returns:
            Dictionary with energy data for this timestep
        """
        # Calculate generation and consumption
        generation_kwh = self.solar_panel.calculate_generation(
            timestamp, solar_radiation, temperature, cloud_coverage
        )
        
        # Add some randomness to consumption (deterministic based on timestamp to avoid jumping values)
        # Using a seed derived from timestamp and house_id for stability
        # Note: we use int(timestamp.timestamp()) // 360 for 6-minute stability if passed as such,
        # but the timestamp itself is the source of truth.
        seed = int(timestamp.timestamp()) + self.house_id
        rng = np.random.RandomState(seed)
        random_factor = rng.uniform(0.85, 1.15)
        
        consumption_kwh = self.consumption_profile.calculate_consumption(
            timestamp, random_factor, occupancy
        )
        
        # Calculate net energy (generation - consumption)
        net_energy_kwh = generation_kwh - consumption_kwh
        
        # Use current battery state for this step (we may not persist it if update_state=False)
        battery_soc = self.battery_soc
        
        # Handle battery (if present)
        battery_charged = 0.0
        battery_discharged = 0.0
        exported_kwh = 0.0
        imported_kwh = 0.0
        
        if self.battery_capacity_kwh > 0:
            # Surplus: charge battery or export
            if net_energy_kwh > 0:
                available_capacity = self.battery_capacity_kwh - battery_soc
                charge_amount = min(net_energy_kwh * self.battery_efficiency, available_capacity)
                battery_soc += charge_amount
                battery_charged = charge_amount
                exported_kwh = net_energy_kwh - (charge_amount / self.battery_efficiency)
            elif net_energy_kwh < 0:
                energy_needed = abs(net_energy_kwh)
                if battery_soc > 0:
                    discharge_amount = min(energy_needed / self.battery_efficiency, battery_soc)
                    battery_soc -= discharge_amount
                    battery_discharged = discharge_amount * self.battery_efficiency
                    energy_needed -= battery_discharged
                if energy_needed > 0:
                    imported_kwh = energy_needed
        else:
            if net_energy_kwh > 0:
                exported_kwh = net_energy_kwh
            else:
                imported_kwh = abs(net_energy_kwh)
        
        if update_state:
            self.battery_soc = battery_soc
            self.total_generated += generation_kwh
            self.total_consumed += consumption_kwh
            self.total_exported += exported_kwh
            self.total_imported += imported_kwh
        
        return {
            'house_id': self.house_id,
            'house_address': self.house_address,
            'owner_name': self.owner_name,
            'timestamp': timestamp.isoformat(),
            'energy_generated': round(generation_kwh, 3),
            'energy_consumed': round(consumption_kwh, 3),
            'energy_surplus': round(generation_kwh - consumption_kwh, 3),
            'exported_to_grid': round(exported_kwh, 3),
            'imported_from_grid': round(imported_kwh, 3),
            'battery_soc': round(battery_soc, 3),
            'battery_charged': round(battery_charged, 3),
            'battery_discharged': round(battery_discharged, 3),
            'solar_radiation': round(solar_radiation, 2),
            'temperature': round(temperature, 2),
            'cloud_coverage': round(cloud_coverage, 2),
        }
    
    def get_statistics(self) -> Dict:
        """Get cumulative statistics for the house."""
        return {
            'house_id': self.house_id,
            'total_generated_kwh': round(self.total_generated, 3),
            'total_consumed_kwh': round(self.total_consumed, 3),
            'total_exported_kwh': round(self.total_exported, 3),
            'total_imported_kwh': round(self.total_imported, 3),
            'net_export_kwh': round(self.total_exported - self.total_imported, 3),
            'self_sufficiency': round(
                (1 - self.total_imported / max(self.total_consumed, 0.001)) * 100, 2
            ) if self.total_consumed > 0 else 0.0
        }

