
import os
import django
import sys

# Set up Django environment
sys.path.append('d:\\git\\WATTRIX')
sys.path.append('d:\\git\\WATTRIX\\backend')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from backend.apps.blockchain.services.web3_service import get_web3_service
from django.conf import settings

def check_onchain_status():
    try:
        ws = get_web3_service()
        backend_address = ws.w3.eth.account.from_key(ws.private_key).address
        print(f"Backend address: {backend_address}")
        
        backend_prosumer_id = ws.get_prosumer_id(backend_address)
        print(f"Backend prosumer ID: {backend_prosumer_id}")
        
        owner_onchain = ws.contract.functions.owner().call()
        print(f"Contract owner: {owner_onchain}")
        
        is_backend_owner = (backend_address.lower() == owner_onchain.lower())
        print(f"Is backend owner? {is_backend_owner}")
        
        # Check total prosumers
        total = ws.contract.functions.getTotalProsumers().call()
        print(f"Total prosumers on-chain: {total}")
        
    except Exception as e:
        print(f"Error checking on-chain status: {e}")

if __name__ == "__main__":
    check_onchain_status()
