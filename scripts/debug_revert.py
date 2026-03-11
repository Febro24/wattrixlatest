
import os
import django
import sys
from decimal import Decimal

# Set up Django environment
sys.path.append('d:\\git\\WATTRIX')
sys.path.append('d:\\git\\WATTRIX\\backend')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from backend.apps.blockchain.services.web3_service import get_web3_service
from web3.exceptions import ContractLogicError

def debug_create_listing():
    ws = get_web3_service()
    backend_address = ws.w3.eth.account.from_key(ws.private_key).address
    print(f"Backend address: {backend_address}")
    
    # Check if backend is owner
    owner = ws.contract.functions.owner().call()
    print(f"Contract owner: {owner}")
    
    # Get a registered prosumer
    from backend.apps.energy_trading.models import Prosumer
    prosumer = Prosumer.objects.filter(blockchain_prosumer_id__isnull=False).first()
    if not prosumer:
        print("No registered prosumer found in DB")
        return
        
    print(f"Testing with prosumer: {prosumer.user.username} ({prosumer.wallet_address})")
    print(f"Blockchain ID: {prosumer.blockchain_prosumer_id}")
    
    # Test on-chain: is user registered?
    onchain_id = ws.contract.functions.addressToProsumerId(ws.get_account(prosumer.wallet_address)).call()
    print(f"On-chain prosumer ID: {onchain_id}")
    
    energy_amount = int(Decimal("0.5") * Decimal("1e18"))
    price_per_kwh = 1000000000000000 # 0.001 ETH in wei
    expires_in_hours = 24
    
    print(f"Attempting estimate_gas for createEnergyListingFor...")
    try:
        gas = ws.contract.functions.createEnergyListingFor(
            ws.get_account(prosumer.wallet_address),
            energy_amount,
            price_per_kwh,
            expires_in_hours
        ).estimate_gas({"from": backend_address})
        print(f"Estimate gas success: {gas}")
    except ContractLogicError as e:
        print(f"Estimate gas failed (ContractLogicError): {e}")
        # Try to call it to see if it gives more info
        try:
             ws.contract.functions.createEnergyListingFor(
                ws.get_account(prosumer.wallet_address),
                energy_amount,
                price_per_kwh,
                expires_in_hours
            ).call({"from": backend_address})
        except Exception as e2:
            print(f"Call failed: {e2}")
    except Exception as e:
        print(f"Estimate gas failed (General): {e}")

if __name__ == "__main__":
    debug_create_listing()
