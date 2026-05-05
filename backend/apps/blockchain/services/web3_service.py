# Web3 service for interacting with EnergyTrading smart contract.
import logging
from typing import Dict, Optional, List, Any

from django.conf import settings
from web3 import Web3
from web3.exceptions import ContractLogicError
from web3.middleware import ExtraDataToPOAMiddleware

logger = logging.getLogger(__name__)


class Web3Service:
    """
    Service for interacting with the EnergyTrading smart contract on Polygon.
    """
    
    def __init__(self):
        """Initialize Web3 connection and contract instance."""
        config = settings.BLOCKCHAIN_CONFIG
        
        # Initialize Web3
        self.w3 = Web3(Web3.HTTPProvider(config['WEB3_PROVIDER_URL']))
        
        # Add POA middleware for Polygon (required for testnets)
        self.w3.middleware_onion.inject(ExtraDataToPOAMiddleware, layer=0)
        
        # Verify connection
        if not self.w3.is_connected():
            raise ConnectionError("Failed to connect to blockchain provider")
        
        self.chain_id = config['CHAIN_ID']
        self.contract_address = config.get('CONTRACT_ADDRESS')
        self.private_key = config.get('WEB3_PRIVATE_KEY')
        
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
                    {"internalType": "address", "name": "userAddress", "type": "address"},
                    {"internalType": "string", "name": "houseAddress", "type": "string"}
                ],
                "name": "registerProsumerFor",
                "outputs": [{"internalType": "uint256", "name": "prosumerId", "type": "uint256"}],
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
                    {"internalType": "address", "name": "sellerAddress", "type": "address"},
                    {"internalType": "uint256", "name": "energyAmount", "type": "uint256"},
                    {"internalType": "uint256", "name": "pricePerKWh", "type": "uint256"},
                    {"internalType": "uint256", "name": "expiresInHours", "type": "uint256"}
                ],
                "name": "createEnergyListingFor",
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
                "inputs": [
                    {"internalType": "address", "name": "buyerAddress", "type": "address"},
                    {"internalType": "uint256", "name": "listingId", "type": "uint256"},
                    {"internalType": "uint256", "name": "energyAmount", "type": "uint256"}
                ],
                "name": "buyEnergyFor",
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
            },
            {
                "inputs": [],
                "name": "owner",
                "outputs": [{"internalType": "address", "name": "", "type": "address"}],
                "stateMutability": "view",
                "type": "function"
            }
        ]
    
    def get_account(self, address: str):
        """Get account from address."""
        return self.w3.to_checksum_address(address)

    def _get_nonce(self, account: str) -> int:
        """
        Get a safe nonce for the given account.
        Uses 'pending' to avoid nonce collisions for quick successive txs.
        """
        return self.w3.eth.get_transaction_count(account, "pending")

    def _build_common_tx_params(
        self,
        account: str,
        value: int = 0,
        gas: Optional[int] = None,
    ) -> Dict[str, Any]:
        """
        Build the common transaction parameter dictionary.
        """
        gas_price = self.w3.eth.gas_price
        params: Dict[str, Any] = {
            "from": account,
            "nonce": self._get_nonce(account),
            "gasPrice": gas_price,
            "chainId": self.chain_id,
        }
        if value:
            params["value"] = value
        if gas:
            params["gas"] = gas
        return params

    def _ensure_private_key(self):
        """Ensure that a private key is configured for signing."""
        if not self.private_key:
            raise ValueError("Private key not configured for Web3Service")

    def _format_tx_receipt_with_events(
        self,
        receipt,
        event_name: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Format a transaction receipt into a standard response dict and optionally
        extract event data for a specific event name.
        """
        tx_hash_hex = receipt.transactionHash.hex()
        event_data: Optional[Dict[str, Any]] = None

        if event_name and self.contract:
            try:
                event_class = getattr(self.contract.events, event_name)
                logs = event_class().process_receipt(receipt)
                if logs:
                    # For our use-cases we care about the first occurrence
                    event_data = dict(logs[0]["args"])
            except Exception as e:
                logger.error(
                    f"Failed to process event {event_name} from receipt {tx_hash_hex}: {e}",
                    exc_info=True,
                )

        polygonscan_url = f"https://amoy.polygonscan.com/tx/{tx_hash_hex}"

        return {
            "tx_hash": tx_hash_hex,
            "block_number": receipt.blockNumber,
            "gas_used": receipt.gasUsed,
            "event_data": event_data,
            "polygonscan_url": polygonscan_url,
        }
    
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
        if not self.private_key:
            return {"success": False, "error": "Private key not configured"}

        try:
            signed_txn = self.w3.eth.account.sign_transaction(transaction, self.private_key)
            tx_hash = self.w3.eth.send_raw_transaction(signed_txn.raw_transaction)
            receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)

            # Get prosumer ID from event
            event_logs = self.contract.events.ProsumerRegistered().process_receipt(receipt)
            prosumer_id = None
            if event_logs:
                prosumer_id = event_logs[0]["args"]["prosumerId"]

            formatted = self._format_tx_receipt_with_events(receipt, "ProsumerRegistered")
            formatted.update({"prosumer_id": prosumer_id, "success": True})
            logger.info(
                f"Prosumer registered on-chain. "
                f"prosumer_id={prosumer_id}, tx_hash={formatted['tx_hash']}, "
                f"block={formatted['block_number']}, gas_used={formatted['gas_used']}"
            )
            return formatted

        except ContractLogicError as e:
            logger.error(f"registerProsumer reverted: {e}", exc_info=True)
            return {"success": False, "error": f"Contract reverted: {str(e)}"}
        except Exception as e:
            logger.error(f"Error in register_prosumer transaction: {e}", exc_info=True)
            return {"success": False, "error": str(e)}

    def register_prosumer_for(self, user_address: str, house_address: str) -> Dict:
        """
        Register a prosumer on behalf of an address (only owner/backend).
        
        Args:
            user_address: Address to register
            house_address: Physical address of the house
            
        Returns:
            Dict with transaction result
        """
        if not self.contract:
            raise ValueError("Contract not initialized")
        
        target_account = self.get_account(user_address)
        backend_address = self.w3.eth.account.from_key(self.private_key).address
        
        # Build transaction using registerProsumerFor
        transaction = self.contract.functions.registerProsumerFor(target_account, house_address).build_transaction({
            'from': backend_address,
            'nonce': self.w3.eth.get_transaction_count(backend_address),
            'gas': 300000,
            'gasPrice': self.w3.eth.gas_price,
        })
        
        try:
            signed_txn = self.w3.eth.account.sign_transaction(transaction, self.private_key)
            tx_hash = self.w3.eth.send_raw_transaction(signed_txn.raw_transaction)
            receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)

            formatted = self._format_tx_receipt_with_events(receipt, "ProsumerRegistered")
            formatted["success"] = True
            logger.info(f"Prosumer registered for {user_address} by owner. ProsumerId={formatted.get('event_data', {}).get('prosumerId')}")
            return formatted

        except Exception as e:
            logger.error(f"Error in register_prosumer_for: {e}", exc_info=True)
            return {"success": False, "error": str(e)}

    def ensure_backend_registered(self) -> Optional[int]:
        """
        Check if backend account is registered as a prosumer, register if not.
        Returns prosumer_id.
        """
        if not self.contract or not self.private_key:
            return None
            
        backend_address = self.w3.eth.account.from_key(self.private_key).address
        prosumer_id = self.get_prosumer_id(backend_address)
        
        if prosumer_id:
            return prosumer_id
            
        logger.info(f"Registering backend address {backend_address} as default prosumer...")
        result = self.register_prosumer(backend_address, "Wattrix System Account")
        if result.get("success"):
            return result.get("prosumer_id")
        return None
    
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

    # ============================
    #  Energy trading write paths
    # ============================

    def create_energy_listing(
        self,
        wallet_address: str,
        energy_amount: int,
        price_per_kwh: int,
        expires_in_hours: int,
    ) -> Dict[str, Any]:
        """
        Create an energy listing on-chain.

        Args:
            wallet_address: Seller wallet address (EOA owning the prosumer)
            energy_amount: Energy amount in kWh scaled by 1e18 (see contract docs)
            price_per_kwh: Price per kWh in wei
            expires_in_hours: Listing expiry in hours (0 for no expiry)

        Returns:
            Dict containing tx_hash, block_number, gas_used, event_data, polygonscan_url
        """
        if not self.contract:
            raise ValueError("Contract not initialized")

        # Ensure backend address is a registered prosumer
        self.ensure_backend_registered()

        self._ensure_private_key()

        account = self.get_account(wallet_address)
        backend_address = self.w3.eth.account.from_key(self.private_key).address

        # Prepare function call
        # Use createEnergyListingFor so the user address is registered as the seller on-chain
        # even though the backend signs the transaction.
        fn = self.contract.functions.createEnergyListingFor(
            account,
            energy_amount,
            price_per_kwh,
            expires_in_hours,
        )

        # Estimate gas for safety and revert pre-checks
        try:
            gas_estimate = fn.estimate_gas({"from": backend_address})
        except ContractLogicError as e:
            logger.error(f"createEnergyListingFor reverted during estimation: {e}", exc_info=True)
            return {"success": False, "error": f"Contract reverted: {str(e)}"}
        except Exception as e:
            logger.error(f"Gas estimation failed for createEnergyListingFor: {e}", exc_info=True)
            gas_estimate = 250000  # fall back to a sane upper bound

        tx_params = self._build_common_tx_params(
            account=backend_address,
            gas=int(gas_estimate * 1.2),  # add 20% safety margin
        )

        try:
            transaction = fn.build_transaction(tx_params)
            signed_txn = self.w3.eth.account.sign_transaction(transaction, self.private_key)
            tx_hash = self.w3.eth.send_raw_transaction(signed_txn.raw_transaction)
            logger.info(
                f"Sent createEnergyListingFor tx_hash={tx_hash.hex()} "
                f"for={account}, energy_amount={energy_amount}, price_per_kwh={price_per_kwh}"
            )
            receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)

            result = self._format_tx_receipt_with_events(receipt, "EnergyListingCreated")
            result["success"] = True
            logger.info(
                "Energy listing created on-chain via proxy. "
                f"listing_event={result['event_data']}, tx_hash={result['tx_hash']}, "
                f"block={result['block_number']}, gas_used={result['gas_used']}"
            )
            return result

        except ContractLogicError as e:
            logger.error(f"createEnergyListingFor reverted: {e}", exc_info=True)
            return {"success": False, "error": f"Contract reverted: {str(e)}"}
        except Exception as e:
            logger.error(f"Error sending createEnergyListingFor transaction: {e}", exc_info=True)
            return {"success": False, "error": str(e)}

    def buy_energy(
        self,
        wallet_address: str,
        listing_id: int,
        energy_amount: int,
        total_price: int,
    ) -> Dict[str, Any]:
        """
        Execute an on-chain energy purchase.

        Args:
            wallet_address: Buyer wallet address
            listing_id: On-chain listing ID
            energy_amount: Amount in kWh scaled by 1e18
            total_price: Expected total price in wei (used for msg.value and balance check)

        Returns:
            Dict containing tx_hash, block_number, gas_used, event_data, polygonscan_url
        """
        if not self.contract:
            raise ValueError("Contract not initialized")

        account = self.get_account(wallet_address)
        backend_address = self.w3.eth.account.from_key(self.private_key).address

        # Ensure backend address is a registered prosumer
        self.ensure_backend_registered()

        self._ensure_private_key()

        # Validate on-chain wallet balance before attempting tx
        try:
            onchain_balance = self.w3.eth.get_balance(backend_address)
            # Rough upper bound: price + 2x typical gas cost at current gasPrice
            gas_price = self.w3.eth.gas_price
            # Assume up to 300k gas for safety
            max_gas = 300000
            required_balance = total_price + gas_price * max_gas
            if onchain_balance < required_balance:
                logger.warning(
                    "Insufficient on-chain balance for buyEnergy. "
                    f"account={backend_address}, balance={onchain_balance}, required>={required_balance}"
                )
                return {
                    "success": False,
                    "error": "Insufficient on-chain balance to cover payment and gas.",
                    "onchain_balance": onchain_balance,
                    "required_min_balance": required_balance,
                }
        except Exception as e:
            logger.error(f"Failed to check on-chain balance for {backend_address}: {e}", exc_info=True)
            # Do not proceed if we cannot safely validate balance
            return {"success": False, "error": "Failed to validate on-chain wallet balance"}

        # Use buyEnergyFor so the user address is registered as the buyer on-chain
        fn = self.contract.functions.buyEnergyFor(account, listing_id, energy_amount)

        # Estimate gas with payment value
        try:
            gas_estimate = fn.estimate_gas({"from": backend_address, "value": total_price})
        except ContractLogicError as e:
            logger.error(f"buyEnergyFor reverted during estimation: {e}", exc_info=True)
            return {"success": False, "error": f"Contract reverted: {str(e)}"}
        except Exception as e:
            logger.error(f"Gas estimation failed for buyEnergyFor: {e}", exc_info=True)
            gas_estimate = 300000

        tx_params = self._build_common_tx_params(
            account=backend_address,
            value=total_price,
            gas=int(gas_estimate * 1.2),
        )

        try:
            transaction = fn.build_transaction(tx_params)
            signed_txn = self.w3.eth.account.sign_transaction(transaction, self.private_key)
            tx_hash = self.w3.eth.send_raw_transaction(signed_txn.raw_transaction)
            logger.info(
                f"Sent buyEnergyFor tx_hash={tx_hash.hex()} for={account}, "
                f"listing_id={listing_id}, energy_amount={energy_amount}, "
                f"total_price={total_price}"
            )
            receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)

            result = self._format_tx_receipt_with_events(receipt, "EnergyTraded")
            result["success"] = True
            logger.info(
                "Energy trade executed on-chain via proxy. "
                f"trade_event={result['event_data']}, tx_hash={result['tx_hash']}, "
                f"block={result['block_number']}, gas_used={result['gas_used']}"
            )
            return result

        except ContractLogicError as e:
            logger.error(f"buyEnergyFor reverted: {e}", exc_info=True)
            return {"success": False, "error": f"Contract reverted: {str(e)}"}
        except Exception as e:
            logger.error(f"Error sending buyEnergyFor transaction: {e}", exc_info=True)
            return {"success": False, "error": str(e)}


    def get_wallet_balance(self, wallet_address: str) -> int:
        """Get the native token balance in wei for the given wallet address."""
        if not self.is_connected() or not wallet_address:
            return 0
        try:
            account = self.get_account(wallet_address)
            return self.w3.eth.get_balance(account)
        except Exception as e:
            logger.error(f"Error getting balance for {wallet_address}: {e}")
            return 0

# Singleton instance
_web3_service = None


def get_web3_service() -> Web3Service:
    """Get or create Web3Service singleton."""
    global _web3_service
    if _web3_service is None:
        _web3_service = Web3Service()
    return _web3_service

