"""
Web3 service for interacting with EnergyTrading smart contract.
"""
import logging
from web3 import Web3
from web3.middleware import geth_poa_middleware
from django.conf import settings
import json
from typing import Dict, Optional, List

logger = logging.getLogger(__name__)


class Web3Service:
    """
    Service for interacting with the EnergyTrading smart contract on Polygon.
    """
    
    def __init__(self):
        """Initialize Web3 connection and contract instance."""
        config = settings.BLOCKCHAIN_CONFIG
        
        # Initialize Web3
        self.w3 = Web3(Web3.HTTPProvider(config['PROVIDER_URL']))
        
        # Add POA middleware for Polygon (required for testnets)
        self.w3.middleware_onion.inject(geth_poa_middleware, layer=0)
        
        # Verify connection
        if not self.w3.is_connected():
            raise ConnectionError("Failed to connect to blockchain provider")
        
        self.chain_id = config['CHAIN_ID']
        self.contract_address = config.get('CONTRACT_ADDRESS')
        self.private_key = config.get('PRIVATE_KEY')
        
        # Load contract ABI (should be stored in a file or environment)
        # For now, we'll define the key functions we need
        self.contract_abi = self._get_contract_abi()
        
        if self.contract_address:
            self.contract = self.w3.eth.contract(
                address=Web3.to_checksum_address(self.contract_address),
                abi=self.contract_abi
            )
        else:
            self.contract = None
            logger.warning("Contract address not configured. Contract calls will fail.")
    
    def _get_contract_abi(self) -> List[Dict]:
        """
        Get the contract ABI.
        In production, this should be loaded from the compiled contract artifacts.
        """
        # This is a simplified ABI with only the functions we need
        # In production, load from contracts/artifacts/
        return [
            {
                "inputs": [{"internalType": "string", "name": "houseAddress", "type": "string"}],
                "name": "registerProsumer",
                "outputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
                "stateMutability": "nonpayable",
                "type": "function"
            },
            {
                "inputs": [
                    {"internalType": "uint256", "name": "energyAmount", "type": "uint256"},
                    {"internalType": "uint256", "name": "pricePerKWh", "type": "uint256"},
                    {"internalType": "uint256", "name": "expiresInHours", "type": "uint256"}
                ],
                "name": "createEnergyListing",
                "outputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
                "stateMutability": "nonpayable",
                "type": "function"
            },
            {
                "inputs": [
                    {"internalType": "uint256", "name": "listingId", "type": "uint256"},
                    {"internalType": "uint256", "name": "energyAmount", "type": "uint256"}
                ],
                "name": "buyEnergy",
                "outputs": [],
                "stateMutability": "payable",
                "type": "function"
            },
            {
                "inputs": [{"internalType": "address", "name": "", "type": "address"}],
                "name": "addressToProsumerId",
                "outputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
                "stateMutability": "view",
                "type": "function"
            },
            {
                "inputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
                "name": "prosumers",
                "outputs": [
                    {"internalType": "uint256", "name": "id", "type": "uint256"},
                    {"internalType": "string", "name": "houseAddress", "type": "string"},
                    {"internalType": "uint256", "name": "registeredAt", "type": "uint256"},
                    {"internalType": "bool", "name": "isActive", "type": "bool"},
                    {"internalType": "uint256", "name": "totalEnergySold", "type": "uint256"},
                    {"internalType": "uint256", "name": "totalEnergyBought", "type": "uint256"}
                ],
                "stateMutability": "view",
                "type": "function"
            },
            {
                "inputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
                "name": "listings",
                "outputs": [
                    {"internalType": "uint256", "name": "id", "type": "uint256"},
                    {"internalType": "uint256", "name": "sellerId", "type": "uint256"},
                    {"internalType": "address", "name": "sellerAddress", "type": "address"},
                    {"internalType": "uint256", "name": "energyAmount", "type": "uint256"},
                    {"internalType": "uint256", "name": "pricePerKWh", "type": "uint256"},
                    {"internalType": "uint256", "name": "createdAt", "type": "uint256"},
                    {"internalType": "uint256", "name": "expiresAt", "type": "uint256"},
                    {"internalType": "bool", "name": "isActive", "type": "bool"},
                    {"internalType": "uint256", "name": "availableAmount", "type": "uint256"}
                ],
                "stateMutability": "view",
                "type": "function"
            },
            {
                "inputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
                "name": "transactions",
                "outputs": [
                    {"internalType": "uint256", "name": "id", "type": "uint256"},
                    {"internalType": "uint256", "name": "listingId", "type": "uint256"},
                    {"internalType": "uint256", "name": "buyerId", "type": "uint256"},
                    {"internalType": "uint256", "name": "sellerId", "type": "uint256"},
                    {"internalType": "address", "name": "buyerAddress", "type": "address"},
                    {"internalType": "address", "name": "sellerAddress", "type": "address"},
                    {"internalType": "uint256", "name": "energyAmount", "type": "uint256"},
                    {"internalType": "uint256", "name": "totalPrice", "type": "uint256"},
                    {"internalType": "uint256", "name": "timestamp", "type": "uint256"}
                ],
                "stateMutability": "view",
                "type": "function"
            },
            {
                "anonymous": False,
                "inputs": [
                    {"indexed": True, "internalType": "uint256", "name": "prosumerId", "type": "uint256"},
                    {"indexed": True, "internalType": "address", "name": "userAddress", "type": "address"},
                    {"indexed": False, "internalType": "string", "name": "houseAddress", "type": "string"},
                    {"indexed": False, "internalType": "uint256", "name": "timestamp", "type": "uint256"}
                ],
                "name": "ProsumerRegistered",
                "type": "event"
            },
            {
                "anonymous": False,
                "inputs": [
                    {"indexed": True, "internalType": "uint256", "name": "listingId", "type": "uint256"},
                    {"indexed": True, "internalType": "uint256", "name": "sellerId", "type": "uint256"},
                    {"indexed": True, "internalType": "address", "name": "sellerAddress", "type": "address"},
                    {"indexed": False, "internalType": "uint256", "name": "energyAmount", "type": "uint256"},
                    {"indexed": False, "internalType": "uint256", "name": "pricePerKWh", "type": "uint256"},
                    {"indexed": False, "internalType": "uint256", "name": "timestamp", "type": "uint256"}
                ],
                "name": "EnergyListingCreated",
                "type": "event"
            },
            {
                "anonymous": False,
                "inputs": [
                    {"indexed": True, "internalType": "uint256", "name": "transactionId", "type": "uint256"},
                    {"indexed": True, "internalType": "uint256", "name": "listingId", "type": "uint256"},
                    {"indexed": True, "internalType": "uint256", "name": "buyerId", "type": "uint256"},
                    {"indexed": False, "internalType": "uint256", "name": "sellerId", "type": "uint256"},
                    {"indexed": False, "internalType": "address", "name": "buyerAddress", "type": "address"},
                    {"indexed": False, "internalType": "address", "name": "sellerAddress", "type": "address"},
                    {"indexed": False, "internalType": "uint256", "name": "energyAmount", "type": "uint256"},
                    {"indexed": False, "internalType": "uint256", "name": "totalPrice", "type": "uint256"},
                    {"indexed": False, "internalType": "uint256", "name": "timestamp", "type": "uint256"}
                ],
                "name": "EnergyTraded",
                "type": "event"
            }
        ]
    
    def get_account(self, address: str):
        """Get account from address."""
        return self.w3.to_checksum_address(address)
    
    def register_prosumer(self, wallet_address: str, house_address: str) -> Dict:
        """
        Register a prosumer on the blockchain.
        
        Args:
            wallet_address: Ethereum address of the prosumer
            house_address: Physical address of the house
            
        Returns:
            Dict with transaction hash and prosumer ID
        """
        if not self.contract:
            raise ValueError("Contract not initialized")
        
        account = self.get_account(wallet_address)
        
        # Build transaction
        transaction = self.contract.functions.registerProsumer(house_address).build_transaction({
            'from': account,
            'nonce': self.w3.eth.get_transaction_count(account),
            'gas': 200000,
            'gasPrice': self.w3.eth.gas_price,
        })
        
        # Sign transaction (requires private key)
        # In production, this should be handled by the user's wallet
        if self.private_key:
            signed_txn = self.w3.eth.account.sign_transaction(transaction, self.private_key)
            tx_hash = self.w3.eth.send_raw_transaction(signed_txn.rawTransaction)
            receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
            
            # Get prosumer ID from event
            event_logs = self.contract.events.ProsumerRegistered().process_receipt(receipt)
            if event_logs:
                prosumer_id = event_logs[0]['args']['prosumerId']
                return {
                    'tx_hash': tx_hash.hex(),
                    'prosumer_id': prosumer_id,
                    'success': True
                }
        
        return {'success': False, 'error': 'Private key not configured'}
    
    def get_prosumer_id(self, wallet_address: str) -> Optional[int]:
        """Get blockchain prosumer ID for a wallet address."""
        if not self.contract:
            return None
        
        account = self.get_account(wallet_address)
        prosumer_id = self.contract.functions.addressToProsumerId(account).call()
        return prosumer_id if prosumer_id > 0 else None
    
    def get_listing(self, listing_id: int) -> Optional[Dict]:
        """Get listing data from blockchain."""
        if not self.contract:
            return None
        
        try:
            listing_data = self.contract.functions.listings(listing_id).call()
            return {
                'id': listing_data[0],
                'seller_id': listing_data[1],
                'seller_address': listing_data[2],
                'energy_amount': listing_data[3],
                'price_per_kwh': listing_data[4],
                'created_at': listing_data[5],
                'expires_at': listing_data[6],
                'is_active': listing_data[7],
                'available_amount': listing_data[8],
            }
        except Exception as e:
            logger.error(f"Error fetching listing {listing_id}: {e}")
            return None
    
    def get_transaction(self, transaction_id: int) -> Optional[Dict]:
        """Get transaction data from blockchain."""
        if not self.contract:
            return None
        
        try:
            tx_data = self.contract.functions.transactions(transaction_id).call()
            return {
                'id': tx_data[0],
                'listing_id': tx_data[1],
                'buyer_id': tx_data[2],
                'seller_id': tx_data[3],
                'buyer_address': tx_data[4],
                'seller_address': tx_data[5],
                'energy_amount': tx_data[6],
                'total_price': tx_data[7],
                'timestamp': tx_data[8],
            }
        except Exception as e:
            logger.error(f"Error fetching transaction {transaction_id}: {e}")
            return None
    
    def is_connected(self) -> bool:
        """Check if Web3 connection is active."""
        return self.w3.is_connected()


# Singleton instance
_web3_service = None


def get_web3_service() -> Web3Service:
    """Get or create Web3Service singleton."""
    global _web3_service
    if _web3_service is None:
        _web3_service = Web3Service()
    return _web3_service

