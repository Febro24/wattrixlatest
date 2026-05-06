import uuid
from django.utils import timezone

def generate_trade_id() -> str:
    """
    Generate a human-readable unique trade ID.
    Format: TRADE-YYYYMMDD-XXXXX (where XXXXX is a unique suffix)
    """
    date_str = timezone.now().strftime('%Y%m%d')
    unique_suffix = str(uuid.uuid4())[:5].upper()
    return f"TRADE-{date_str}-{unique_suffix}"

def calculate_tokens_for_energy(energy_amount_kwh: float) -> float:
    """
    Calculate the total token cost for a given energy amount using progressive domestic slabs.
    Slabs (in Tokens/INR):
    - 0-50 units: 3.35
    - 51-100 units: 4.25
    - 101-150 units: 5.35
    - 151-200 units: 7.20
    - Above 200 units: 7.20
    
    Returns total cost in tokens (assuming 1 token = ₹1).
    """
    total_cost = 0.0
    remaining = float(energy_amount_kwh)

    # Slab 1: 0-50
    tier1 = min(remaining, 50.0)
    total_cost += tier1 * 3.35
    remaining -= tier1
    if remaining <= 0: return round(total_cost, 2)

    # Slab 2: 51-100
    tier2 = min(remaining, 50.0)
    total_cost += tier2 * 4.25
    remaining -= tier2
    if remaining <= 0: return round(total_cost, 2)

    # Slab 3: 101-150
    tier3 = min(remaining, 50.0)
    total_cost += tier3 * 5.35
    remaining -= tier3
    if remaining <= 0: return round(total_cost, 2)

    # Slab 4: Above 150
    total_cost += remaining * 7.20
    
    return round(total_cost, 2)
