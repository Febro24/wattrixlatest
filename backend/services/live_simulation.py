"""
In-memory live simulation state for the dashboard.

Provides current-state and update-house logic using the simulation engine.
Overrides apply only to the active engine; no historical DB modification.
"""
import logging
import sys
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional

logger = logging.getLogger(__name__)

# Ensure simulation package is importable (repo root = parent of backend)
_REPO_ROOT = Path(__file__).resolve().parent.parent.parent
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

# Lazy imports after path is set
_engine = None
_engine_prosumer_ids = None
_house_overrides = {}  # house_id -> { solar_capacity_kw, base_load_kw, battery_capacity_kwh }
_weather_overrides = {} # { solar_radiation, temperature, cloud_coverage }


def _get_prosumer_list_for_engine():
    """Prosumers to include in the engine: all active (single shared engine)."""
    from backend.apps.energy_trading.models import Prosumer
    qs = Prosumer.objects.filter(is_active=True).order_by('id')
    return list(qs.values('id', 'house_address', 'user__username'))


def _build_engine(prosumer_list: List[Dict]) -> Any:
    from simulation.scenarios.house_profiles import create_houses_for_prosumers
    from simulation.engines.weather_generator import WeatherGenerator
    from simulation.engines.simulation_engine import SimulationEngine
    from datetime import timedelta
    houses = create_houses_for_prosumers(prosumer_list)
    if not houses:
        return None
    start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    end = start + timedelta(days=30)
    weather = WeatherGenerator(
        location_latitude=9.5916,
        base_temperature=27.0,
        temperature_amplitude=4.0,
        cloud_probability=0.3,
    )
    engine = SimulationEngine(
        houses=houses,
        weather_generator=weather,
        start_date=start,
        end_date=end,
        timestep_hours=1,
        default_latitude=9.5916,
        default_longitude=76.5222,
    )
    return engine


def _get_engine():
    """Return the live simulation engine, building or refreshing from DB prosumers."""
    global _engine, _engine_prosumer_ids
    prosumer_list = _get_prosumer_list_for_engine()
    if not prosumer_list:
        return None
    ids = tuple(p['id'] for p in prosumer_list)
    if _engine is None or _engine_prosumer_ids != ids:
        _engine = _build_engine(prosumer_list)
        _engine_prosumer_ids = ids
        if _engine:
            # Re-apply house overrides
            if _house_overrides:
                for hid, overrides in _house_overrides.items():
                    for k, v in overrides.items():
                        _engine.set_house_override(hid, **{k: v})
            # Re-apply weather overrides
            if _weather_overrides:
                _engine.set_weather_override(**_weather_overrides)
                
    return _engine


def get_overrides() -> Dict[int, Dict[str, float]]:
    """Return copy of in-memory overrides (house_id -> params)."""
    return dict(_house_overrides)


def _user_visible_house_ids(user) -> Optional[set]:
    """House IDs the user is allowed to see: their prosumer only, or all if staff."""
    if not user or not user.is_authenticated:
        return set()
    from backend.apps.energy_trading.models import Prosumer
    if getattr(user, 'is_staff', False):
        return None  # None = all
    try:
        p = Prosumer.objects.get(user=user, is_active=True)
        return {p.id}
    except Prosumer.DoesNotExist:
        return set()


def get_current_state(user=None, all_houses=False) -> List[Dict[str, Any]]:
    """
    Run one timestep at current time (read-only, no state update) and return houses' metrics.
    
    Args:
        user: The requesting user.
        all_houses: If True, returns all houses regardless of user permissions (for admin/control panel).
        
    Returns list of house data dicts.
    """
    engine = _get_engine()
    if engine is None:
        return []
        
    allowed = None
    if not all_houses:
        allowed = _user_visible_house_ids(user)
        if allowed is not None and not allowed:
            return []
            
    engine.house_overrides = dict(_house_overrides)
    engine.apply_overrides()
    
    # Ensure weather overrides are applied
    if _weather_overrides:
        engine.set_weather_override(**_weather_overrides)
        
    now = datetime.now()
    # Round to 6 minutes: ensure values stay constant within a 6-minute window
    minutes = (now.minute // 6) * 6
    rounded_now = now.replace(minute=minutes, second=0, microsecond=0)
    
    step_data = engine.run_single_timestep(timestamp=rounded_now, update_state=False)
    result = []
    for i, d in enumerate(step_data):
        hid = d['house_id']
        if allowed is not None and hid not in allowed:
            continue
        result.append({
            'house_id': hid,
            'house_address': d.get('house_address', ''),
            'owner_name': d.get('owner_name', ''),
            'energy_generated': d['energy_generated'],
            'energy_consumed': d['energy_consumed'],
            'energy_surplus': d['energy_surplus'],
            'battery_level': d['battery_soc'],
            'exported_to_grid': d['exported_to_grid'],
            'imported_from_grid': d['imported_from_grid'],
            'timestamp': d['timestamp'],
            'solar_capacity_kw': engine.houses[i].solar_panel.capacity_kw,
            'base_load_kw': engine.houses[i].consumption_profile.base_load_kw,
            'battery_capacity_kwh': engine.houses[i].battery_capacity_kwh,
            'solar_radiation': d.get('solar_radiation'),
            'temperature': d.get('temperature'),
            'cloud_coverage': d.get('cloud_coverage'),
            'is_weather_overridden': d.get('is_weather_overridden', False)
        })
    return result


def update_house(user, house_id: int, solar_capacity_kw: Optional[float] = None,
                 base_load_kw: Optional[float] = None,
                 battery_capacity_kwh: Optional[float] = None) -> Optional[Dict[str, Any]]:
    """
    Update in-memory overrides for a house, recalculate current timestep, return that house's data.
    Does not affect historical stored data. User must be allowed to edit (own prosumer or staff).
    """
    global _house_overrides
    allowed = _user_visible_house_ids(user)
    if allowed is not None and house_id not in allowed:
        return None
    engine = _get_engine()
    if engine is None:
        return None
    house_ids = [h.house_id for h in engine.houses]
    if house_id not in house_ids:
        return None
    if house_id not in _house_overrides:
        _house_overrides[house_id] = {}
    if solar_capacity_kw is not None:
        _house_overrides[house_id]['solar_capacity_kw'] = float(solar_capacity_kw)
    if base_load_kw is not None:
        _house_overrides[house_id]['base_load_kw'] = float(base_load_kw)
    if battery_capacity_kwh is not None:
        _house_overrides[house_id]['battery_capacity_kwh'] = float(battery_capacity_kwh)
    engine.house_overrides = dict(_house_overrides)
    engine.apply_overrides()
    now = datetime.now()
    # Round to 6 minutes: ensure values stay constant within a 6-minute window
    minutes = (now.minute // 6) * 6
    rounded_now = now.replace(minute=minutes, second=0, microsecond=0)
    
    step_data = engine.run_single_timestep(timestamp=rounded_now, update_state=False)
    house_obj = next((h for h in engine.houses if h.house_id == house_id), None)
    for d in step_data:
        if d['house_id'] == house_id:
            return {
                'house_id': d['house_id'],
                'house_address': d.get('house_address', ''),
                'owner_name': d.get('owner_name', ''),
                'energy_generated': d['energy_generated'],
                'energy_consumed': d['energy_consumed'],
                'energy_surplus': d['energy_surplus'],
                'battery_level': d['battery_soc'],
                'exported_to_grid': d['exported_to_grid'],
                'imported_from_grid': d['imported_from_grid'],
                'timestamp': d['timestamp'],
                'solar_capacity_kw': house_obj.solar_panel.capacity_kw if house_obj else None,
                'base_load_kw': house_obj.consumption_profile.base_load_kw if house_obj else None,
                'battery_capacity_kwh': house_obj.battery_capacity_kwh if house_obj else None,
            }
    return None


def update_weather(solar_radiation: Optional[float] = None,
                   temperature: Optional[float] = None,
                   cloud_coverage: Optional[float] = None) -> Dict[str, Any]:
    """
    Update weather overrides for the live engine.
    Returns the new weather state.
    """
    global _engine, _weather_overrides
    engine = _get_engine()
    if engine is None:
        return {}
    
    overrides = {}
    if solar_radiation is not None:
        overrides['solar_radiation'] = float(solar_radiation)
    if temperature is not None:
        overrides['temperature'] = float(temperature)
    if cloud_coverage is not None:
        overrides['cloud_coverage'] = float(cloud_coverage)
    
    # Update global storage
    _weather_overrides.update(overrides)
        
    engine.set_weather_override(**overrides)
    
    # Run a quick check to get current weather stats
    # We do a 'dry run' timestep to fetch what the engine sees
    now = datetime.now()
    # Round to 6 minutes: ensure values stay constant within a 6-minute window
    minutes = (now.minute // 6) * 6
    rounded_now = now.replace(minute=minutes, second=0, microsecond=0)
    
    # Ensure overrides are applied
    # Ensure weather overrides are applied
    if _weather_overrides:
        engine.set_weather_override(**_weather_overrides)
        
    step_data = engine.run_single_timestep(timestamp=rounded_now, update_state=False)
    if not step_data:
        return {}
        
    # Pick the first house's weather data as reference
    w_data = step_data[0]
    return {
        'solar_radiation': w_data.get('solar_radiation'),
        'temperature': w_data.get('temperature'),
        'cloud_coverage': w_data.get('cloud_coverage'),
        'is_overridden': w_data.get('is_weather_overridden', False)
    }
