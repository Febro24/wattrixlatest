# Wattrix Simulation Module Documentation

This document provides a comprehensive overview of the Wattrix Simulation Module, including file descriptions, computation logic, system integration, and data generation details.

---

## 1. Module Overview
The Simulation Module is a pure software engine designed to model the energy dynamics of smart houses. It simulates solar energy generation, household energy consumption, and battery storage behavior over time. The primary goal is to generate realistic energy data that can be used to test and demonstrate the Wattrix energy trading platform without requiring physical hardware.

---

## 2. File-by-File Breakdown

### Root Files
- **`run_simulation.py`**: The main entry point script. It initializes the Django environment, fetches active prosumers from the database, sets up the simulation engine, runs the simulation, and persists the results back to the database or exports them to JSON.
- **`weather_adapter.py`**: A bridge between different weather sources. It can switch between synthetic weather (generated via formulas) and real weather (fetched from NASA POWER and Open-Meteo APIs). It includes an in-memory caching mechanism to optimize API calls.
- **`requirements.txt`**: List of Python dependencies required for the simulation module (e.g., `numpy`, `requests`, `django`).

### `models/` Directory
- **`house.py`**: Contains the core logic for the simulation entities:
    - `SolarPanel`: Logic for calculating solar generation based on environmental factors.
    - `ConsumptionProfile`: Logic for modeling household consumption patterns.
    - `SmartHouse`: The aggregate model that combines solar, consumption, and battery storage to simulate a single timestep.

### `engines/` Directory
- **`simulation_engine.py`**: The coordinator. It manages the simulation loop, advances time, applies overrides for interactive sessions, and handles data aggregation and export.
- **`weather_generator.py`**: Contains the logic for generating synthetic weather data (solar radiation, temperature, cloud coverage) using mathematical models (sine waves, normal distributions).

### `scenarios/` Directory
- **`house_profiles.py`**: Defines predefined house configurations (e.g., "Energy-Efficient Home", "Large Solar System"). It provides utility functions to create house instances based on these profiles or database prosumers.

### `outputs/` Directory
- **`results/`**: Stores generated JSON simulation data.
- **`logs/`**: Stores execution logs.
- **`visualizations/`**: (Optional) Stores charts generated from simulation results.

---

## 3. How Data is Computed

The simulation operates in discrete **timesteps** (default: 1 hour). For each timestep, the following calculations are performed for every house:

### A. Solar Generation Calculation
The `SolarPanel.calculate_generation` method uses the following factors:
- **Solar Radiation**: Base radiation in W/m².
- **Solar Angle Factor**: A bell curve centered at noon, adjusted by the day of the year (seasonal variation).
- **Temperature Effect**: Efficiency drops by ~0.4% for every degree above 25°C.
- **Cloud Factor**: Overcast skies can reduce generation by up to 70%.
- **Panel Efficiency & Area**: Converts physical radiation into electrical power (kW).
- **Age Degradation**: Panels lose efficiency over time (default 0.5% per year).

### B. Energy Consumption Calculation
The `ConsumptionProfile.calculate_consumption` method models daily human behavior:
- **Daily Cycles**: Peaks in the morning (6-9 AM) and evening (5-10 PM); lower during the day and night.
- **Weekly Patterns**: Consumption increases by ~20% on weekends.
- **Seasonal Adjustments**: Higher consumption in winter (heating) and summer (AC).
- **Occupancy**: Consumption varies based on whether the house is currently occupied.
- **Random Variation**: A noise factor (±15%) is applied to avoid perfectly repetitive data.

### C. Energy Balance & Battery Management
The `SmartHouse.simulate_timestep` method calculates the net energy:
`Net Energy = Generation - Consumption`

- **If Surplus (Net > 0)**:
    1. Charge the battery (if present and not full).
    2. Export any remaining energy to the grid.
- **If Deficit (Net < 0)**:
    1. Discharge the battery (if present and not empty).
    2. Import any remaining required energy from the grid.

---

## 4. Connection to the System

The simulation is deeply integrated with the Wattrix ecosystem:

1. **Database Integration**: `run_simulation.py` connects to the Django database to:
    - Fetch active `Prosumer` records to determine which houses to simulate.
    - Persist results via `backend.services.simulation_persistence.persist_simulation_data`.
2. **Backend Services**: The simulation results are stored in the `EnergyData` model in the backend, which the frontend then consumes to display dashboards and charts.
3. **Interactive Mode**: The backend can call the `SimulationEngine` directly to run a single "live" timestep, allowing the UI to show real-time metrics and respond to parameter overrides (e.g., changing solar capacity on the fly).
4. **Automated Trading**: When configured with `--auto-create-listings`, the simulation automatically creates energy trade listings in the `Listing` model whenever a prosumer has a surplus.

---

## 5. Generated Data Structure

### Energy Data (JSON)
The main output is a JSON file containing metadata and a list of energy records:
```json
{
  "simulation_metadata": {
    "start_date": "2024-01-01T00:00:00",
    "num_houses": 8,
    "timestep_hours": 1
  },
  "energy_data": [
    {
      "prosumer_id": 1,
      "timestamp": "2024-01-01T12:00:00",
      "energy_generated": 4.25,
      "energy_consumed": 0.85,
      "energy_surplus": 3.40,
      "exported_to_grid": 2.10,
      "imported_from_grid": 0.0,
      "battery_soc": 10.0,
      "temperature": 22.5,
      "solar_radiation": 850.0
    }
  ]
}
```

---

## 6. Systematics & Nuances

- **Weather Sources**: 
    - **Synthetic**: Deterministic and predictable, useful for debugging.
    - **Real**: Uses `USE_REAL_WEATHER=true` env var. Fetches actual historical or forecast data for a specific latitude/longitude.
- **In-Memory Overrides**: The engine supports temporary overrides for `solar_capacity_kw`, `base_load_kw`, and `battery_capacity_kwh`. These allow "What-if" scenarios in the dashboard without modifying the underlying house profiles or database records.
- **Stability**: Randomness in consumption is seeded with the `timestamp + house_id`, ensuring that if you re-run the same simulation period, you get the same "random" results (deterministic randomness).
- **Performance**: The engine can simulate approximately 1000 timesteps per second per house, making it efficient for generating months of historical data in seconds.
- **Fallbacks**: If the real weather APIs fail, the system automatically falls back to the synthetic generator to ensure the simulation never crashes.
