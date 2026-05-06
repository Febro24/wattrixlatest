"""
Blockchain event listener service.

Listens to smart contract events and syncs data to the database.
"""
import logging
from typing import Optional
from web3 import Web3
from django.conf import settings
from django.utils import timezone
from datetime import datetime, timezone as dt_timezone

from backend.apps.energy_trading.models import Prosumer, EnergyListing, Transaction, Wallet, WalletTransaction
from backend.apps.blockchain.services.web3_service import get_web3_service
from backend.utils.trade_utils import generate_trade_id, calculate_tokens_for_energy

logger = logging.getLogger(__name__)


class BlockchainEventListener:
    """
    Listens to blockchain events and syncs to database.
    """
    
    def __init__(self):
        self.web3_service = get_web3_service()
        self.contract = self.web3_service.contract
        
        if not self.contract:
            logger.warning("Contract not initialized, event listening disabled")
    
    def sync_listing_from_blockchain(self, listing_id: int) -> Optional[EnergyListing]:
        """
        Sync a listing from blockchain to database.
        
        Args:
            listing_id: Blockchain listing ID
            
        Returns:
            EnergyListing instance or None
        """
        try:
            listing_data = self.web3_service.get_listing(listing_id)
            if not listing_data:
                return None
            
            # Convert wei to decimal
            from decimal import Decimal
            
            energy_amount = Decimal(listing_data['energy_amount']) / Decimal(1e18)
            available_amount = Decimal(listing_data['available_amount']) / Decimal(1e18)
            price_per_kwh = listing_data['price_per_kwh']
            
            # Get prosumer by blockchain ID
            try:
                prosumer = Prosumer.objects.get(
                    blockchain_prosumer_id=listing_data['seller_id']
                )
            except Prosumer.DoesNotExist:
                logger.warning(f"Prosumer with blockchain_id {listing_data['seller_id']} not found")
                return None
            
            # Get or create listing
            listing, created = EnergyListing.objects.get_or_create(
                blockchain_listing_id=listing_id,
                defaults={
                    'prosumer': prosumer,
                    'energy_amount': energy_amount,
                    'available_amount': available_amount,
                    'price_per_kwh': price_per_kwh,
                    'is_active': listing_data['is_active'],
                    'expires_at': datetime.fromtimestamp(
                        listing_data['expires_at'], tz=dt_timezone.utc
                    ) if listing_data['expires_at'] > 0 else None,
                    'created_at': datetime.fromtimestamp(
                        listing_data['created_at'], tz=dt_timezone.utc
                    ),
                }
            )
            
            if not created:
                # Update existing listing
                listing.available_amount = available_amount
                listing.is_active = listing_data['is_active']
                if listing_data['expires_at'] > 0:
                    listing.expires_at = datetime.fromtimestamp(
                        listing_data['expires_at'], tz=dt_timezone.utc
                    )
                listing.save()
            
            logger.info(f"Synced listing {listing_id} from blockchain")
            return listing
            
        except Exception as e:
            logger.error(f"Error syncing listing {listing_id}: {e}")
            return None
    
    def sync_transaction_from_blockchain(self, transaction_id: int) -> Optional[Transaction]:
        """
        Sync a transaction from blockchain to database.
        
        Args:
            transaction_id: Blockchain transaction ID
            
        Returns:
            Transaction instance or None
        """
        try:
            tx_data = self.web3_service.get_transaction(transaction_id)
            if not tx_data:
                return None
            
            # Convert wei to decimal
            from decimal import Decimal
            
            energy_amount = Decimal(tx_data['energy_amount']) / Decimal(1e18)
            total_price = tx_data['total_price']
            
            # Get prosumers
            try:
                buyer = Prosumer.objects.get(blockchain_prosumer_id=tx_data['buyer_id'])
                seller = Prosumer.objects.get(blockchain_prosumer_id=tx_data['seller_id'])
            except Prosumer.DoesNotExist as e:
                logger.warning(f"Prosumer not found: {e}")
                return None
            
            # Get listing
            try:
                listing = EnergyListing.objects.get(
                    blockchain_listing_id=tx_data['listing_id']
                )
            except EnergyListing.DoesNotExist:
                logger.warning(f"Listing {tx_data['listing_id']} not found")
                listing = None
            
            # Get or create transaction
            tokens_per_kwh = settings.WALLET_CONFIG.get('TOKENS_PER_KWH', 10.0)
            co2_factor = settings.WALLET_CONFIG.get('CO2_SAVINGS_PER_KWH', 0.716)
            
            transaction, created = Transaction.objects.get_or_create(
                blockchain_transaction_id=transaction_id,
                defaults={
                    'trade_id': generate_trade_id(),
                    'listing': listing,
                    'buyer': buyer,
                    'seller': seller,
                    'energy_amount': energy_amount,
                    'total_price': total_price,
                    'price_per_kwh': listing.price_per_kwh if listing else (Decimal(total_price) / energy_amount if energy_amount > 0 else 0),
                    'tokens_spent': calculate_tokens_for_energy(float(energy_amount)),
                    'co2_saved': float(energy_amount) * co2_factor,
                    'timestamp': datetime.fromtimestamp(
                        tx_data['timestamp'], tz=dt_timezone.utc
                    ),
                }
            )
            
            if created:
                tokens_spent = transaction.tokens_spent
                # Perform wallet transfers (atomic operation)

                # Perform wallet transfers (atomic operation)
                from django.db import transaction as db_transaction
                try:
                    with db_transaction.atomic():
                        # 1. Debit Buyer
                        buyer_wallet, _ = Wallet.objects.get_or_create(user=buyer.user)
                        buyer_wallet.token_balance -= float(tokens_spent)
                        buyer_wallet.save(update_fields=['token_balance'])
                        
                        WalletTransaction.objects.create(
                            wallet=buyer_wallet,
                            amount=-float(tokens_spent),
                            transaction_type='DEBIT',
                            linked_trade=transaction,
                            reference_id=f"DEBIT-{transaction.trade_id}"
                        )

                        # 2. Credit Seller
                        seller_wallet, _ = Wallet.objects.get_or_create(user=seller.user)
                        seller_wallet.token_balance += float(tokens_spent)
                        seller_wallet.save(update_fields=['token_balance'])
                        
                        WalletTransaction.objects.create(
                            wallet=seller_wallet,
                            amount=float(tokens_spent),
                            transaction_type='CREDIT',
                            linked_trade=transaction,
                            reference_id=f"CREDIT-{transaction.trade_id}"
                        )
                        
                        logger.info(f"Wallet settlement complete for trade {transaction.trade_id}: {tokens_spent} tokens")
                except Exception as e:
                    logger.error(f"Wallet settlement failed for trade {transaction.trade_id}: {e}")

                logger.info(f"Synced transaction {transaction_id} from blockchain")
            
            return transaction
            
        except Exception as e:
            logger.error(f"Error syncing transaction {transaction_id}: {e}")
            return None
    
    def listen_for_new_listings(self, from_block: int = 0, to_block: str = 'latest'):
        """
        Listen for new EnergyListingCreated events.
        
        Args:
            from_block: Block number to start from
            to_block: Block number to end at ('latest' for current)
        """
        if not self.contract:
            return
        
        try:
            events = self.contract.events.EnergyListingCreated.get_logs(
                fromBlock=from_block,
                toBlock=to_block
            )
            
            for event in events:
                listing_id = event['args']['listingId']
                self.sync_listing_from_blockchain(listing_id)
                logger.info(f"Processed EnergyListingCreated event for listing {listing_id}")
                
        except Exception as e:
            logger.error(f"Error listening for listing events: {e}")
    
    def listen_for_new_transactions(self, from_block: int = 0, to_block: str = 'latest'):
        """
        Listen for new EnergyTraded events.
        
        Args:
            from_block: Block number to start from
            to_block: Block number to end at ('latest' for current)
        """
        if not self.contract:
            return
        
        try:
            events = self.contract.events.EnergyTraded.get_logs(
                fromBlock=from_block,
                toBlock=to_block
            )
            
            for event in events:
                transaction_id = event['args']['transactionId']
                self.sync_transaction_from_blockchain(transaction_id)
                logger.info(f"Processed EnergyTraded event for transaction {transaction_id}")
                
        except Exception as e:
            logger.error(f"Error listening for transaction events: {e}")


def sync_blockchain_events():
    """
    Periodic function to sync blockchain events to database.
    
    Can be called by a cron job or celery task.
    """
    listener = BlockchainEventListener()
    
    # Get last synced block (store in database or cache)
    # For now, sync last 100 blocks
    current_block = listener.web3_service.w3.eth.block_number
    from_block = max(0, current_block - 100)
    
    logger.info(f"Syncing blockchain events from block {from_block} to {current_block}")
    
    listener.listen_for_new_listings(from_block, current_block)
    listener.listen_for_new_transactions(from_block, current_block)
    
    logger.info("Blockchain event sync complete")

