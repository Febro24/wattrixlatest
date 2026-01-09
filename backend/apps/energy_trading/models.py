"""
Models for energy generation, consumption, and trading data.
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

    def __str__(self):
        return f"Listing {self.id} - {self.energy_amount} kWh @ {self.price_per_kwh} wei"


class Transaction(models.Model):
    """
    Records energy trading transactions.
    Synced with blockchain transactions.
    """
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
    timestamp = models.DateTimeField()
    blockchain_tx_hash = models.CharField(max_length=66, unique=True, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['buyer', '-timestamp']),
            models.Index(fields=['seller', '-timestamp']),
            models.Index(fields=['-timestamp']),
        ]

    def __str__(self):
        return f"Transaction {self.id} - {self.energy_amount} kWh from {self.seller.user.username} to {self.buyer.user.username}"

