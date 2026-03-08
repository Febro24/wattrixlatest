
import sys
import os
from datetime import datetime
from pathlib import Path

# Add project root to path
sys.path.insert(0, os.getcwd())

from simulation.engines.simulation_engine import SimulationEngine
from simulation.models.house import SmartHouse, SolarPanel, ConsumptionProfile

def test_simulation_control():
    print("Starting Simulation Control Verification...")
    
    # 1. Setup Mock Houses
    houses = []
    for i in range(2):
        house = SmartHouse(
            house_id=i,
            house_address=f"House {i}",
            solar_panel=SolarPanel(capacity_kw=5.0),
            battery_capacity_kwh=10.0,
            consumption_profile=ConsumptionProfile(base_load_kw=1.0)
        )
        houses.append(house)
        
    engine = SimulationEngine(houses=houses)
    
    # 2. Test House Override
    print("\n[Test] House Override...")
    engine.set_house_override(0, solar_capacity_kw=10.0, base_load_kw=2.0)
    engine.apply_overrides()
    
    assert houses[0].solar_panel.capacity_kw == 10.0, "House 0 Solar Capacity not updated"
    assert houses[0].consumption_profile.base_load_kw == 2.0, "House 0 Base Load not updated"
    assert houses[1].solar_panel.capacity_kw == 5.0, "House 1 Solar Capacity should be unchanged"
    print("PASS: House overrides applied correctly.")

    # 3. Test Weather Override
    print("\n[Test] Weather Override...")
    # Run step without overrides
    step1 = engine.run_single_timestep()
    temp1 = step1[0]['temperature']
    
    # Set override
    engine.set_weather_override(temperature=50.0, solar_radiation=1000.0)
    
    # Run step with overrides
    step2 = engine.run_single_timestep()
    temp2 = step2[0]['temperature']
    solar2 = step2[0]['solar_radiation']
    is_overridden = step2[0]['is_weather_overridden']
    
    assert temp2 == 50.0, f"Weather Temp Override failed. Expected 50.0, got {temp2}"
    assert solar2 == 1000.0, f"Weather Solar Override failed. Expected 1000.0, got {solar2}"
    assert is_overridden is True, "is_weather_overridden flag missing or False"
    print("PASS: Weather overrides applied correctly.")
    
    print("\nAll verification tests passed!")

if __name__ == "__main__":
    test_simulation_control()
