
import os
import django
import sys

# Set up Django environment
sys.path.append('d:\\git\\WATTRIX')
sys.path.append('d:\\git\\WATTRIX\\backend')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from backend.apps.energy_trading.models import Prosumer
from backend.apps.blockchain.services.web3_service import get_web3_service

def register_all_prosumers():
    ws = get_web3_service()
    prosumers = Prosumer.objects.filter(wallet_address__isnull=False, blockchain_prosumer_id__isnull=True)
    
    print(f"Found {prosumers.count()} prosumers with wallet but no blockchain ID.")
    
    for p in prosumers:
        print(f"Registering {p.user.username} ({p.wallet_address}) on-chain...")
        try:
            # First check if accidentally already registered
            bid = ws.get_prosumer_id(p.wallet_address)
            if bid:
                print(f"  Already registered on-chain with ID {bid}. Updating DB...")
                p.blockchain_prosumer_id = bid
                p.save()
                continue
                
            result = ws.register_prosumer_for(p.wallet_address, p.house_address)
            if result.get("success"):
                # Result event data might contain prosumerId
                event_data = result.get("event_data") or {}
                # Sometimes it's in the root of formatted result if extracted correctly
                bid = event_data.get("prosumerId") or ws.get_prosumer_id(p.wallet_address)
                p.blockchain_prosumer_id = bid
                p.save()
                print(f"  Successfully registered! Blockchain ID: {bid}")
            else:
                print(f"  Failed to register: {result.get('error')}")
        except Exception as e:
            print(f"  Error: {e}")

if __name__ == "__main__":
    register_all_prosumers()
