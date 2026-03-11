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
