import os
import django
import sys

# Setup Django environment
sys.path.append('d:\\git\\WATTRIX')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.config.settings.development')
django.setup()

from backend.apps.energy_trading.models import Transaction
from backend.utils.trade_utils import generate_trade_id
from django.conf import settings

def fix_missing_trade_ids():
    txs = Transaction.objects.filter(trade_id__isnull=True) | Transaction.objects.filter(trade_id='')
    count = txs.count()
    print(f"Found {count} transactions with missing trade_id")
    
    tokens_per_kwh = settings.WALLET_CONFIG.get('TOKENS_PER_KWH', 10.0)
    co2_factor = settings.WALLET_CONFIG.get('CO2_SAVINGS_PER_KWH', 0.716)
    
    for tx in txs:
        tx.trade_id = generate_trade_id()
        # Also fix tokens_spent and co2_saved if they are 0
        if not tx.tokens_spent:
            tx.tokens_spent = float(tx.energy_amount) * tokens_per_kwh
        if not tx.co2_saved:
            tx.co2_saved = float(tx.energy_amount) * co2_factor
        tx.save()
        print(f"Updated Transaction {tx.id} with trade_id {tx.trade_id}")

if __name__ == "__main__":
    fix_missing_trade_ids()
