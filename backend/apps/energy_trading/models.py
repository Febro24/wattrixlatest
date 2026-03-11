"""
Models for energy generation, consumption, and trading data.

This module contains the core data models for the WATTRIX P2P renewable energy trading system:

1. Prosumer: Represents a house/user that can both generate and consume energy
2. EnergyData: Historical energy generation and consumption records
3. EnergyListing: Active energy listings on the marketplace
4. Transaction (EnergyTransaction): Completed energy trades with trade_id, CO₂ savings, and token costs
5. Wallet: Off-chain token-based wallet (OneToOne with User)
6. WalletTransaction: Records of wallet credits/debits, linked to energy trades

Key Features:
- Off-chain token system (no Ethereum/MetaMask required)
- Atomic trade execution with wallet operations
- CO₂ savings tracking for environmental impact
- Human-readable trade IDs for invoice generation
"""
from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
from django.utils import timezone


class Prosumer(models.Model):
    """
    Represents a house/prosumer that can generate and consume energy.
    Linked to blockchain prosumer ID.
    """
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='prosumer')
    blockchain_prosumer_id = models.BigIntegerField(unique=True, null=True, blank=True)
    house_address = models.CharField(max_length=200)
    wallet_address = models.CharField(max_length=42, unique=True, null=True, blank=True)
    is_active = models.BooleanField(default=True)
    total_energy_generated = models.DecimalField(
        max_digits=15, decimal_places=3, default=0,
        validators=[MinValueValidator(0)]
    )
    total_energy_consumed = models.DecimalField(
        max_digits=15, decimal_places=3, default=0,
        validators=[MinValueValidator(0)]
    )
    total_energy_sold = models.DecimalField(
        max_digits=15, decimal_places=3, default=0,
        validators=[MinValueValidator(0)]
    )
    total_energy_bought = models.DecimalField(
        max_digits=15, decimal_places=3, default=0,
        validators=[MinValueValidator(0)]
    )
    energy_balance = models.DecimalField(
        max_digits=15, decimal_places=3, default=0,
        help_text="Current energy balance (received from trades) in kWh"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Prosumer {self.id} - {self.user.username}"


class EnergyData(models.Model):
    """
    Stores historical energy generation and consumption data.
    """
    prosumer = models.ForeignKey(Prosumer, on_delete=models.CASCADE, related_name='energy_data')
    timestamp = models.DateTimeField()
    energy_generated = models.DecimalField(
        max_digits=10, decimal_places=3, default=0,
        validators=[MinValueValidator(0)],
        help_text="Energy generated in kWh"
    )
    energy_consumed = models.DecimalField(
        max_digits=10, decimal_places=3, default=0,
        validators=[MinValueValidator(0)],
        help_text="Energy consumed in kWh"
    )
    energy_surplus = models.DecimalField(
        max_digits=10, decimal_places=3, default=0,
        help_text="Energy surplus (generated - consumed) in kWh"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['prosumer', '-timestamp']),
            models.Index(fields=['-timestamp']),
        ]
        unique_together = [['prosumer', 'timestamp']]

    def __str__(self):
        return f"{self.prosumer.user.username} - {self.timestamp}"


class EnergySimulationData(models.Model):
    """
    Stores comprehensive simulation data per timestep for a prosumer.
    """
    prosumer = models.ForeignKey(Prosumer, on_delete=models.CASCADE, related_name='simulation_data')
    timestamp = models.DateTimeField()
    energy_generated = models.DecimalField(max_digits=12, decimal_places=4, default=0)
    energy_consumed = models.DecimalField(max_digits=12, decimal_places=4, default=0)
    energy_surplus = models.DecimalField(max_digits=12, decimal_places=4, default=0)
    
    # Grid interaction
    exported_to_grid = models.DecimalField(max_digits=12, decimal_places=4, default=0)
    imported_from_grid = models.DecimalField(max_digits=12, decimal_places=4, default=0)
    
    # Battery state
    battery_soc = models.DecimalField(max_digits=12, decimal_places=4, default=0)
    battery_charged = models.DecimalField(max_digits=12, decimal_places=4, default=0)
    battery_discharged = models.DecimalField(max_digits=12, decimal_places=4, default=0)
    
    # Weather context
    solar_radiation = models.DecimalField(max_digits=10, decimal_places=4, null=True, blank=True)
    temperature = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    cloud_coverage = models.DecimalField(max_digits=5, decimal_places=3, null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['prosumer', '-timestamp']),
            models.Index(fields=['-timestamp']),
        ]
        unique_together = [['prosumer', 'timestamp']]

    def __str__(self):
        return f"SimData {self.prosumer.user.username} - {self.timestamp}"


class ProsumerSimulation(models.Model):
    """
    User-editable simulation parameters per prosumer.
    Each prosumer can edit only their own record (enforced in API).
    Used for simulation inputs; blockchain and global pricing are read-only.
    """
    DEMAND_PROFILE_CHOICES = [
        ('residential', 'Residential'),
        ('commercial', 'Commercial'),
        ('industrial', 'Industrial'),
        ('energy_efficient', 'Energy Efficient'),
        ('high_consumption', 'High Consumption'),
    ]

    prosumer = models.OneToOneField(
        Prosumer,
        on_delete=models.CASCADE,
        related_name='simulation',
        primary_key=True,
    )
    energy_production = models.DecimalField(
        max_digits=12,
        decimal_places=3,
        default=0,
        validators=[MinValueValidator(0)],
        help_text="Energy production in kWh (editable by prosumer)",
    )
    energy_consumption = models.DecimalField(
        max_digits=12,
        decimal_places=3,
        default=0,
        validators=[MinValueValidator(0)],
        help_text="Energy consumption in kWh (editable by prosumer)",
    )
    battery_level = models.DecimalField(
        max_digits=12,
        decimal_places=3,
        default=0,
        validators=[MinValueValidator(0)],
        help_text="Battery level in kWh (editable by prosumer)",
    )
    selling_price = models.DecimalField(
        max_digits=20,
        decimal_places=0,
        default=0,
        validators=[MinValueValidator(0)],
        help_text="Selling price per kWh in wei (editable by prosumer)",
    )
    demand_profile = models.CharField(
        max_length=32,
        choices=DEMAND_PROFILE_CHOICES,
        default='residential',
        help_text="Demand profile: residential, commercial, etc.",
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Prosumer simulation"
        verbose_name_plural = "Prosumer simulations"

    def __str__(self):
        return f"Simulation for Prosumer {self.prosumer_id}"


class EnergyListing(models.Model):
    """
    Represents an energy listing on the marketplace.
    Synced with blockchain listing.
    """
    blockchain_listing_id = models.BigIntegerField(unique=True, null=True, blank=True)
    prosumer = models.ForeignKey(Prosumer, on_delete=models.CASCADE, related_name='listings')
    energy_amount = models.DecimalField(
        max_digits=10, decimal_places=3,
        validators=[MinValueValidator(0.1)],
        help_text="Energy amount in kWh"
    )
    available_amount = models.DecimalField(
        max_digits=10, decimal_places=3,
        validators=[MinValueValidator(0)],
        help_text="Available energy amount in kWh"
    )
    price_per_kwh = models.DecimalField(
        max_digits=20, decimal_places=0,
        validators=[MinValueValidator(1)],
        help_text="Price per kWh in wei"
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    blockchain_tx_hash = models.CharField(max_length=66, null=True, blank=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['is_active', '-created_at']),
            models.Index(fields=['prosumer', '-created_at']),
        ]

    def save(self, *args, **kwargs):
        """
        Enforce blockchain as the source of truth for active listings.

        New listings must originate from on-chain events and therefore must have
        a blockchain_listing_id. Direct ORM-based creation of active listings
        without a blockchain reference is not allowed.
        """
        if self.pk is None and self.blockchain_listing_id is None:
            raise ValueError(
                "Direct EnergyListing creation is disabled. "
                "Listings must be created on-chain and synced via blockchain events."
            )
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Listing {self.id} - {self.energy_amount} kWh @ {self.price_per_kwh} wei"


class Wallet(models.Model):
    """
    Off-chain token-based wallet for users.
    OneToOne relationship with User - created automatically when user signs up.
    Uses TOKENS only (NO Ethereum, NO MetaMask).
    """
    user = models.OneToOneField(
        User, 
        on_delete=models.CASCADE, 
        related_name='wallet'
    )
    token_balance = models.FloatField(
        default=0.0,
        help_text="Current token balance (used for energy trading)"
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-updated_at']

    def __str__(self):
        return f"Wallet {self.id} - {self.user.username} ({self.token_balance} tokens)"

    @property
    def inr_balance(self):
        """
        Display-only INR equivalent of token balance.
        Calculated using WALLET_CONFIG['INR_PER_TOKEN'].
        """
        from django.conf import settings
        return self.token_balance * settings.WALLET_CONFIG.get('INR_PER_TOKEN', 1.0)


class WalletTransaction(models.Model):
    """
    Records wallet transactions (credits, debits, top-ups).
    Links to EnergyTransaction when transaction is part of an energy trade.
    """
    TRANSACTION_TYPE_CHOICES = [
        ('CREDIT', 'Credit'),
        ('DEBIT', 'Debit'),
        ('TOPUP', 'Top-up'),
    ]
    
    wallet = models.ForeignKey(
        Wallet, 
        on_delete=models.CASCADE, 
        related_name='transactions'
    )
    amount = models.FloatField(
        validators=[MinValueValidator(0)],
        help_text="Transaction amount in tokens"
    )
    transaction_type = models.CharField(
        max_length=10,
        choices=TRANSACTION_TYPE_CHOICES,
        help_text="Type of transaction"
    )
    reference_id = models.CharField(
        max_length=100,
        null=True,
        blank=True,
        help_text="External reference ID (e.g., top-up transaction ID)"
    )
    linked_trade = models.ForeignKey(
        'Transaction',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='wallet_transactions',
        help_text="Linked energy trade transaction (if this wallet transaction is from a trade)"
    )
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['wallet', '-timestamp']),
            models.Index(fields=['-timestamp']),
        ]

    def __str__(self):
        trade_ref = f" - Trade {self.linked_trade.trade_id}" if self.linked_trade else ""
        return f"{self.transaction_type} {self.amount} tokens for {self.wallet.user.username}{trade_ref}"


class Transaction(models.Model):
    """
    Records energy trading transactions (also known as EnergyTransaction).
    Synced with blockchain transactions.
    Each trade is linked to wallet transactions for buyer (debit) and seller (credit).
    """
    # Human-readable unique trade ID (format: TRADE-YYYYMMDD-XXXXX)
    trade_id = models.CharField(
        max_length=20,
        unique=True,
        null=True,
        blank=True,
        help_text="Human-readable unique trade identifier"
    )
    blockchain_transaction_id = models.BigIntegerField(unique=True, null=True, blank=True)
    listing = models.ForeignKey(EnergyListing, on_delete=models.PROTECT, related_name='transactions')
    buyer = models.ForeignKey(Prosumer, on_delete=models.PROTECT, related_name='purchases')
    seller = models.ForeignKey(Prosumer, on_delete=models.PROTECT, related_name='sales')
    energy_amount = models.DecimalField(
        max_digits=10, decimal_places=3,
        validators=[MinValueValidator(0.1)],
        help_text="Energy amount traded in kWh"
    )
    total_price = models.DecimalField(
        max_digits=25, decimal_places=0,
        validators=[MinValueValidator(0)],
        help_text="Total price in wei"
    )
    price_per_kwh = models.DecimalField(
        max_digits=20, decimal_places=0,
        validators=[MinValueValidator(1)],
        help_text="Price per kWh in wei"
    )
    tokens_spent = models.FloatField(
        default=0.0,
        help_text="Tokens spent by buyer for this trade (calculated from energy_amount * TOKENS_PER_KWH)"
    )
    co2_saved = models.FloatField(
        default=0.0,
        help_text="CO₂ saved in kg (environmental impact: energy_amount * CO2_SAVINGS_PER_KWH)"
    )
    timestamp = models.DateTimeField()
    blockchain_tx_hash = models.CharField(max_length=66, unique=True, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['buyer', '-timestamp']),
            models.Index(fields=['seller', '-timestamp']),
            models.Index(fields=['-timestamp']),
            models.Index(fields=['trade_id']),
        ]
        # Keep table name as 'energy_trading_transaction' for backward compatibility
        db_table = 'energy_trading_transaction'

    def __str__(self):
        trade_id_str = f" [{self.trade_id}]" if self.trade_id else ""
        return f"Transaction {self.id}{trade_id_str} - {self.energy_amount} kWh from {self.seller.user.username} to {self.buyer.user.username}"


# Alias for backward compatibility
EnergyTransaction = Transaction

