# Wattrix Simulation Module

Simulation engine for modeling smart houses, solar energy generation, and energy consumption patterns in the Wattrix energy trading system.

## Overview

This module simulates:
- **5-10 smart houses** with varying solar capacity and consumption patterns
- **Solar energy generation** with realistic variability (time of day, season, weather)
- **Energy consumption patterns** based on daily and seasonal patterns
- **Surplus and deficit logic** with battery storage options
- **Smart meter behavior** tracking generation, consumption, and grid interactions

## Features

- **No hardware required**: Pure software simulation
- **Realistic patterns**: Weather-based generation, time-of-day consumption
- **Battery storage**: Optional battery systems with charge/discharge logic
- **JSON output**: Compatible with backend API ingestion
- **Configurable scenarios**: Multiple house profiles and weather patterns

## Installation

```bash
pip install -r requirements.txt
```

## Project Structure

```
simulation/
├── models/
│   ├── __init__.py
│   └── house.py                    # House, SolarPanel, ConsumptionProfile models
├── engines/
│   ├── __init__.py
│   ├── weather_generator.py        # Synthetic weather generation
│   └── simulation_engine.py       # Main simulation engine
├── weather_adapter.py             # Weather source: synthetic or real (NASA POWER + Open-Meteo)
├── scenarios/
│   ├── __init__.py
│   └── house_profiles.py           # Predefined house profiles
├── outputs/
│   ├── results/                    # Simulation output data
│   ├── logs/                       # Simulation logs
│   └── visualizations/             # Generated charts (optional)
├── run_simulation.py               # Main simulation script
├── requirements.txt                # Python dependencies
└── README.md                       # This file
```

## Quick Start

### Basic Usage

Run a 30-day simulation with 8 houses:

```bash
python run_simulation.py
```

### Custom Simulation

```bash
python run_simulation.py \
    --days 7 \
    --houses 5 \
    --output outputs/results/my_simulation.json \
    --format-backend
```

**Arguments:**
- `--days`: Number of days to simulate (default: 30)
- `--houses`: Number of houses (1-8, default: 8)
- `--output`: Output JSON file path
- `--start-date`: Start date (YYYY-MM-DD, default: today)
- `--format-backend`: Format output for backend ingestion
- `--lat` / `--lon`: Default location for weather (optional)

### Weather: Synthetic vs Real APIs

Weather can come from the built-in **synthetic** generator or from **real** APIs (NASA POWER + Open-Meteo).

**Example configuration (environment variables):**

```bash
# Use real weather (NASA POWER + Open-Meteo). Omit or set to false for synthetic.
export USE_REAL_WEATHER=true

# Optional: default location (latitude, longitude). Used for real API and synthetic.
export WATTRIX_DEFAULT_LATITUDE=40.0
export WATTRIX_DEFAULT_LONGITUDE=-3.7
```

**Example: run with real weather and custom location**

```bash
USE_REAL_WEATHER=true python run_simulation.py --days 7 --lat 40.4 --lon -3.7
```

**Caching (real weather only):**  
Data is cached in memory by `(date, hour, lat, lon)`. When a timestep is requested, the adapter checks the cache; on a miss it fetches the **entire day** for that location from NASA POWER and Open-Meteo, then fills the cache for all 24 hours. So each (date, location) triggers at most one request per API per day. Lat/lon are rounded to 4 decimals (~11 m) so nearby coordinates reuse the same cache entry.

**Fallback:** If the real APIs fail (timeout, network, or invalid response), the adapter automatically falls back to the synthetic weather generator so the simulation continues.

## Simulation Workflow

### 1. House Initialization

Each house is configured with:
- **Solar Panel System**: Capacity (kW), efficiency, tilt angle
- **Consumption Profile**: Base load, peak multipliers, profile type
- **Battery Storage** (optional): Capacity (kWh), efficiency

### 2. Time Step Simulation

For each hour (timestep):

1. **Weather Generation**:
   - Solar radiation (W/m²) based on time of day and season
   - Temperature with daily and seasonal cycles
   - Cloud coverage with persistence

2. **Energy Generation**:
   - Calculate solar generation based on:
     - Solar radiation
     - Panel capacity and efficiency
     - Temperature effects
     - Cloud coverage
     - Time of day (solar angle)

3. **Energy Consumption**:
   - Calculate consumption based on:
     - Time of day (morning/evening peaks)
     - Day of week (weekend patterns)
     - Season (heating/cooling)
     - Occupancy patterns
     - Random variations

4. **Energy Balance**:
   - Calculate net energy (generation - consumption)
   - Handle battery storage:
     - Surplus: Charge battery or export to grid
     - Deficit: Discharge battery or import from grid
   - Track grid interactions

5. **Data Recording**:
   - Record all values for this timestep
   - Update house statistics

### 3. Data Export

Simulation data is exported as JSON with two formats:

**Backend Format** (with `--format-backend`):
```json
{
  "simulation_metadata": {
    "start_date": "2024-01-01T00:00:00",
    "end_date": "2024-01-31T23:00:00",
    "num_houses": 8,
    "timestep_hours": 1,
    "total_records": 5952
  },
  "energy_data": [
    {
      "prosumer_id": 1,
      "timestamp": "2024-01-01T00:00:00",
      "energy_generated": 0.0,
      "energy_consumed": 1.2,
      "energy_surplus": -1.2,
      "temperature": 10.5,
      "solar_radiation": 0.0
    }
  ]
}
```

**Raw Format** (without `--format-backend`):
Includes additional fields like battery state, grid interactions, etc.

## House Profiles

The simulation includes 8 predefined house profiles:

1. **Energy-Efficient Home** (8 kW solar, 10 kWh battery)
2. **Standard Residential** (5 kW solar, no battery)
3. **Large Solar System** (12 kW solar, 15 kWh battery)
4. **High Consumption** (4 kW solar, no battery)
5. **Balanced Residential** (6 kW solar, 8 kWh battery)
6. **Very Efficient** (10 kW solar, 12 kWh battery)
7. **High Consumption** (3.5 kW solar, no battery)
8. **Modern Home** (7 kW solar, 10 kWh battery)

Each profile has different:
- Solar capacity
- Consumption patterns
- Battery storage (if any)

Profiles are defined in `scenarios/house_profiles.py`. The backend can build houses from DB prosumers via `create_houses_for_prosumers(prosumer_list)` (same profiles by index; no modification of this file).

### Real-time editable simulation (dashboard)

The dashboard can show **live** simulation metrics and allow editing parameters without changing stored profiles or historical data.

- **In-memory overrides**: Editable parameters (`solar_capacity_kw`, `base_load_kw`, `battery_capacity_kwh`) are held in an in-memory override map per house. The engine uses overrides when present; otherwise it uses the default profile.
- **Current timestep**: The backend runs a single timestep at "now" (read-only) to compute live metrics. When a house is updated, overrides are applied and the current timestep is recalculated; the UI gets the updated values immediately.
- **No historical DB change**: Overrides apply only to the active simulation instance. Stored house profiles and historical energy data are not modified.

**Engine API (used by backend):** `set_house_override(house_id, **kwargs)`, `apply_overrides()`, `run_single_timestep(timestamp=None, update_state=False)`.

**HTTP API:** `GET /api/simulation/current-state/` returns all houses with live metrics; `POST /api/simulation/update-house/` with `house_id` and optional `solar_capacity_kw`, `base_load_kw`, `battery_capacity_kwh` updates overrides and returns updated house metrics.

## Output Data Format

### Energy Data Fields

- `prosumer_id`: House identifier
- `timestamp`: ISO format timestamp
- `energy_generated`: Solar generation (kWh)
- `energy_consumed`: Household consumption (kWh)
- `energy_surplus`: Net energy (generation - consumption)
- `exported_to_grid`: Energy exported to grid (kWh)
- `imported_from_grid`: Energy imported from grid (kWh)
- `battery_soc`: Battery state of charge (kWh)
- `temperature`: Ambient temperature (°C)
- `solar_radiation`: Solar radiation (W/m²)
- `cloud_coverage`: Cloud coverage (0-1)

### Statistics Output

The simulation also generates statistics:
- Total generation/consumption per house
- Grid interactions (imports/exports)
- Self-sufficiency percentages
- Average daily values

## Integration with Backend

The simulation output can be ingested by the Django backend:

### Option 1: Direct JSON Import

```python
# backend/management/commands/import_simulation_data.py
import json
from backend.apps.energy_trading.models import EnergyData, Prosumer

def import_simulation_data(json_file_path):
    with open(json_file_path) as f:
        data = json.load(f)
    
    for entry in data['energy_data']:
        prosumer = Prosumer.objects.get(blockchain_prosumer_id=entry['prosumer_id'])
        
        EnergyData.objects.create(
            prosumer=prosumer,
            timestamp=entry['timestamp'],
            energy_generated=entry['energy_generated'],
            energy_consumed=entry['energy_consumed'],
            energy_surplus=entry['energy_surplus']
        )
```

### Option 2: API Endpoint

```python
# POST /api/energy/energy-data/bulk_create/
# Body: simulation JSON data
```

## Example Output

Sample data from a 7-day simulation:

```json
{
  "simulation_metadata": {
    "start_date": "2024-01-15T00:00:00",
    "end_date": "2024-01-22T00:00:00",
    "num_houses": 5,
    "timestep_hours": 1,
    "total_records": 840
  },
  "energy_data": [
    {
      "prosumer_id": 1,
      "timestamp": "2024-01-15T00:00:00",
      "energy_generated": 0.0,
      "energy_consumed": 1.15,
      "energy_surplus": -1.15,
      "temperature": 8.5,
      "solar_radiation": 0.0
    },
    {
      "prosumer_id": 1,
      "timestamp": "2024-01-15T12:00:00",
      "energy_generated": 4.2,
      "energy_consumed": 0.95,
      "energy_surplus": 3.25,
      "temperature": 18.2,
      "solar_radiation": 750.5
    }
  ]
}
```

## Simulation Models

### Solar Generation Model

- Accounts for:
  - Time of day (solar angle)
  - Seasonal variations
  - Weather conditions (clouds, temperature)
  - Panel efficiency and degradation
  - Installation parameters (tilt, azimuth)

### Consumption Model

- Patterns include:
  - Daily cycles (morning/evening peaks)
  - Weekly patterns (weekend differences)
  - Seasonal variations (heating/cooling)
  - Occupancy-based adjustments
  - Random variations for realism

### Battery Model

- Features:
  - Charge/discharge with efficiency losses
  - State of charge tracking
  - Priority: battery first, then grid
  - Surplus charges battery, deficit discharges

## Customization

### Creating Custom House Profiles

```python
from simulation.scenarios.house_profiles import create_house_from_profile

custom_profile = {
    'house_id': 9,
    'house_address': '999 Custom Street',
    'solar_capacity_kw': 15.0,
    'consumption_base_kw': 0.5,
    'consumption_peak_multiplier': 2.0,
    'profile_type': 'energy_efficient',
    'battery_capacity_kwh': 20.0
}

house = create_house_from_profile(custom_profile)
```

### Custom Weather Patterns

```python
from simulation.engines.weather_generator import WeatherGenerator

weather_gen = WeatherGenerator(
    location_latitude=35.0,  # Different location
    base_temperature=20.0,   # Warmer climate
    temperature_amplitude=8.0,
    cloud_probability=0.2    # Less clouds
)
```

## Performance

- **Simulation speed**: ~1000 timesteps/second (1 house, 1 hour timesteps)
- **Memory usage**: ~1 MB per 1000 timesteps
- **Output size**: ~50 KB per house per day (JSON)

For 8 houses over 30 days (5760 timesteps):
- Execution time: ~5-10 seconds
- Output size: ~500 KB

## Future Enhancements

- Real-time simulation mode
- More complex weather models
- Demand response scenarios
- Market price integration
- Visualization tools
- Multi-region support

## License

MIT License

