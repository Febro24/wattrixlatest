"""
Serializers for energy trading API.
"""
from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Prosumer, EnergyData, EnergySimulationData, EnergyListing, Transaction, Wallet, WalletTransaction, ProsumerSimulation


class UserSerializer(serializers.ModelSerializer):
    """Serializer for User model."""
    
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name']


class ProsumerSerializer(serializers.ModelSerializer):
    """Serializer for Prosumer model."""
    user = UserSerializer(read_only=True)
    username = serializers.CharField(source='user.username', read_only=True)
    
    class Meta:
        model = Prosumer
        fields = [
            'id', 'user', 'username', 'blockchain_prosumer_id', 'house_address',
            'wallet_address', 'is_active', 'total_energy_generated',
            'total_energy_consumed', 'total_energy_sold', 'total_energy_bought',
            'energy_balance', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'total_energy_generated', 'total_energy_consumed',
            'total_energy_sold', 'total_energy_bought', 'energy_balance',
            'created_at', 'updated_at'
        ]


class EnergyDataSerializer(serializers.ModelSerializer):
    """Serializer for EnergyData model."""
    prosumer_id = serializers.IntegerField(source='prosumer.id', read_only=True)
    username = serializers.CharField(source='prosumer.user.username', read_only=True)
    
    class Meta:
        model = EnergyData
        fields = [
            'id', 'prosumer_id', 'username', 'timestamp', 'energy_generated',
            'energy_consumed', 'energy_surplus', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class EnergySimulationDataSerializer(serializers.ModelSerializer):
    """Serializer for EnergySimulationData model."""
    prosumer_id = serializers.IntegerField(source='prosumer.id', read_only=True)
    username = serializers.CharField(source='prosumer.user.username', read_only=True)
    
    class Meta:
        model = EnergySimulationData
        fields = [
            'id', 'prosumer_id', 'username', 'timestamp', 
            'energy_generated', 'energy_consumed', 'energy_surplus',
            'exported_to_grid', 'imported_from_grid', 
            'battery_soc', 'battery_charged', 'battery_discharged',
            'solar_radiation', 'temperature', 'cloud_coverage', 
            'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class ProsumerSimulationSerializer(serializers.ModelSerializer):
    """Serializer for ProsumerSimulation (editable by prosumer only)."""
    prosumer_id = serializers.IntegerField(source='prosumer.id', read_only=True)

    class Meta:
        model = ProsumerSimulation
        fields = [
            'prosumer_id', 'energy_production', 'energy_consumption',
            'battery_level', 'selling_price', 'demand_profile', 'updated_at',
        ]
        read_only_fields = ['updated_at']


class EnergyDataCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating EnergyData."""
    
    class Meta:
        model = EnergyData
        fields = ['prosumer', 'timestamp', 'energy_generated', 'energy_consumed']
    
    def create(self, validated_data):
        # Calculate energy surplus
        energy_generated = validated_data.get('energy_generated', 0)
        energy_consumed = validated_data.get('energy_consumed', 0)
        validated_data['energy_surplus'] = energy_generated - energy_consumed
        
        return super().create(validated_data)


class EnergyListingSerializer(serializers.ModelSerializer):
    """Serializer for EnergyListing model."""
    prosumer_id = serializers.IntegerField(source='prosumer.id', read_only=True)
    username = serializers.CharField(source='prosumer.user.username', read_only=True)
    house_address = serializers.CharField(source='prosumer.house_address', read_only=True)
    
    class Meta:
        model = EnergyListing
        fields = [
            'id', 'blockchain_listing_id', 'prosumer_id', 'username', 'house_address',
            'energy_amount', 'available_amount', 'price_per_kwh', 'is_active',
            'created_at', 'expires_at', 'blockchain_tx_hash'
        ]
        read_only_fields = ['id', 'created_at', 'blockchain_tx_hash']


class EnergyListingCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating EnergyListing."""
    
    class Meta:
        model = EnergyListing
        fields = ['prosumer', 'energy_amount', 'price_per_kwh', 'expires_at']
        # prosumer will be set automatically in perform_create, but allow it for validation
    
    def validate_energy_amount(self, value):
        """Validate energy amount."""
        if value <= 0:
            raise serializers.ValidationError('Energy amount must be greater than 0.')
        if value < 0.1:
            raise serializers.ValidationError('Energy amount must be at least 0.1 kWh.')
        return value
    
    def validate_price_per_kwh(self, value):
        """Validate price per kWh."""
        if value <= 0:
            raise serializers.ValidationError('Price per kWh must be greater than 0.')
        if value < 1:
            raise serializers.ValidationError('Price per kWh must be at least 1 wei.')
        return value
    
    def create(self, validated_data):
        # Set available_amount to energy_amount initially
        validated_data['available_amount'] = validated_data['energy_amount']
        return super().create(validated_data)


class TransactionSerializer(serializers.ModelSerializer):
    """Serializer for Transaction (EnergyTransaction) model."""
    listing_id = serializers.IntegerField(source='listing.id', read_only=True)
    buyer_id = serializers.IntegerField(source='buyer.id', read_only=True)
    buyer_username = serializers.CharField(source='buyer.user.username', read_only=True)
    seller_id = serializers.IntegerField(source='seller.id', read_only=True)
    seller_username = serializers.CharField(source='seller.user.username', read_only=True)
    
    class Meta:
        model = Transaction
        fields = [
            'id', 'trade_id', 'blockchain_transaction_id', 'listing_id',
            'buyer_id', 'buyer_username', 'seller_id', 'seller_username',
            'energy_amount', 'total_price', 'price_per_kwh', 'tokens_spent',
            'co2_saved', 'timestamp', 'blockchain_tx_hash', 'created_at'
        ]
        read_only_fields = ['id', 'trade_id', 'tokens_spent', 'co2_saved', 'created_at']


class WalletSerializer(serializers.ModelSerializer):
    """Serializer for Wallet model."""
    username = serializers.CharField(source='user.username', read_only=True)
    inr_balance = serializers.FloatField(read_only=True)
    
    class Meta:
        model = Wallet
        fields = ['id', 'user', 'username', 'token_balance', 'inr_balance', 'updated_at']
        read_only_fields = ['id', 'user', 'updated_at']


class WalletTransactionSerializer(serializers.ModelSerializer):
    """Serializer for WalletTransaction model."""
    wallet_id = serializers.IntegerField(source='wallet.id', read_only=True)
    username = serializers.CharField(source='wallet.user.username', read_only=True)
    linked_trade_id = serializers.CharField(source='linked_trade.trade_id', read_only=True)
    
    class Meta:
        model = WalletTransaction
        fields = [
            'id', 'wallet_id', 'username', 'amount', 'transaction_type',
            'reference_id', 'linked_trade_id', 'timestamp'
        ]
        read_only_fields = ['id', 'timestamp']


class WalletTopupSerializer(serializers.Serializer):
    """Serializer for wallet top-up requests."""
    amount = serializers.FloatField(min_value=0.01)
    payment_method = serializers.ChoiceField(
        choices=['UPI', 'CARD', 'SIMULATED'],
        default='SIMULATED',
        help_text="Payment method (SIMULATED for testing)"
    )
    
    def validate_amount(self, value):
        """Validate top-up amount."""
        if value <= 0:
            raise serializers.ValidationError('Top-up amount must be greater than 0.')
        if value > 1000000:
            raise serializers.ValidationError('Top-up amount cannot exceed 1,000,000 tokens.')
        return value

