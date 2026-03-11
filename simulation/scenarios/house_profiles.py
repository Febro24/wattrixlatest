"""
Predefined house profiles for simulation scenarios.

Different house types with varying solar capacity, consumption patterns, and features.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from models.house import SolarPanel, ConsumptionProfile, SmartHouse


def create_house_profiles() -> list:
    """
    Create a set of predefined house profiles.
    
    Returns:
        List of house configuration dictionaries
    """
    profiles = [
        {
            'house_id': 1,
            'house_address': '123 Solar Street, Green Valley',
            'solar_capacity_kw': 8.0,
            'consumption_base_kw': 0.4,
            'consumption_peak_multiplier': 2.5,
            'profile_type': 'energy_efficient',
            'battery_capacity_kwh': 10.0,
            'description': 'Energy-efficient home with large solar array and battery'
        },
        {
            'house_id': 2,
            'house_address': '456 Renewable Road, Eco City',
            'solar_capacity_kw': 5.0,
            'consumption_base_kw': 0.6,
            'consumption_peak_multiplier': 3.0,
            'profile_type': 'residential',
            'battery_capacity_kwh': 0.0,
            'description': 'Standard residential home with medium solar array'
        },
        {
            'house_id': 3,
            'house_address': '789 Sun Avenue, Solar Town',
            'solar_capacity_kw': 12.0,
            'consumption_base_kw': 0.5,
            'consumption_peak_multiplier': 2.8,
            'profile_type': 'energy_efficient',
            'battery_capacity_kwh': 15.0,
            'description': 'Large solar installation with battery storage'
        },
        {
            'house_id': 4,
            'house_address': '321 Green Lane, Sustainable Suburb',
            'solar_capacity_kw': 4.0,
            'consumption_base_kw': 0.7,
            'consumption_peak_multiplier': 3.5,
            'profile_type': 'high_consumption',
            'battery_capacity_kwh': 0.0,
            'description': 'High consumption home with small solar array'
        },
        {
            'house_id': 5,
            'house_address': '654 Power Place, Energy District',
            'solar_capacity_kw': 6.0,
            'consumption_base_kw': 0.5,
            'consumption_peak_multiplier': 2.5,
            'profile_type': 'residential',
            'battery_capacity_kwh': 8.0,
            'description': 'Balanced residential home with solar and battery'
        },
        {
            'house_id': 6,
            'house_address': '987 Light Boulevard, Bright City',
            'solar_capacity_kw': 10.0,
            'consumption_base_kw': 0.45,
            'consumption_peak_multiplier': 2.2,
            'profile_type': 'energy_efficient',
            'battery_capacity_kwh': 12.0,
            'description': 'Very energy-efficient home with large solar system'
        },
        {
            'house_id': 7,
            'house_address': '147 Energy Court, Modern Town',
            'solar_capacity_kw': 3.5,
            'consumption_base_kw': 0.8,
            'consumption_peak_multiplier': 4.0,
            'profile_type': 'high_consumption',
            'battery_capacity_kwh': 0.0,
            'description': 'High consumption home with minimal solar'
        },
        {
            'house_id': 8,
            'house_address': '258 Clean Street, Future City',
            'solar_capacity_kw': 7.0,
            'consumption_base_kw': 0.55,
            'consumption_peak_multiplier': 2.7,
            'profile_type': 'residential',
            'battery_capacity_kwh': 10.0,
            'description': 'Modern home with good solar and battery setup'
        }
    ]
    
    return profiles


def create_house_from_profile(profile: dict) -> SmartHouse:
    """
    Create a SmartHouse instance from a profile dictionary.
    
    Args:
        profile: House profile dictionary
        
    Returns:
        SmartHouse instance
    """
    solar_panel = SolarPanel(
        capacity_kw=profile['solar_capacity_kw'],
        efficiency=0.18,
        tilt_angle=30.0,
        azimuth=180.0
    )
    
    consumption_profile = ConsumptionProfile(
        base_load_kw=profile['consumption_base_kw'],
        peak_multiplier=profile['consumption_peak_multiplier'],
        profile_type=profile['profile_type']
    )
    
    house = SmartHouse(
        house_id=profile['house_id'],
        house_address=profile['house_address'],
        solar_panel=solar_panel,
        consumption_profile=consumption_profile,
        battery_capacity_kwh=profile.get('battery_capacity_kwh', 0.0),
        battery_efficiency=0.9,
        owner_name=profile.get('owner_name', '')
    )
    
    return house


def create_houses_for_prosumers(prosumer_list: list) -> list:
    """
    Create SmartHouse instances for a list of prosumers (e.g. from backend DB).
    Uses default profiles by index; does not modify house_profiles.py.
    
    Args:
        prosumer_list: List of dicts with 'id' and 'house_address' (e.g. from Prosumer serializer).
        
    Returns:
        List of SmartHouse instances (house_id = prosumer id).
    """
    profiles = create_house_profiles()
    houses = []
    for i, prosumer in enumerate(prosumer_list):
        pid = prosumer.get('id') or prosumer.get('prosumer_id')
        address = prosumer.get('house_address', '') or f"House {pid}"
        profile_index = (pid - 1) % len(profiles) if isinstance(pid, int) else i % len(profiles)
        profile = profiles[profile_index].copy()
        profile['house_id'] = pid
        profile['house_address'] = address
        profile['owner_name'] = prosumer.get('user__username', '')
        houses.append(create_house_from_profile(profile))
    return houses

