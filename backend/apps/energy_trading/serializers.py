"""
Serializers for energy trading API.
"""
from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Prosumer, EnergyData, EnergyListing, Transaction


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
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'total_energy_generated', 'total_energy_consumed',
            'total_energy_sold', 'total_energy_bought', 'created_at', 'updated_at'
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
    
    def create(self, validated_data):
        # Set available_amount to energy_amount initially
        validated_data['available_amount'] = validated_data['energy_amount']
        return super().create(validated_data)


class TransactionSerializer(serializers.ModelSerializer):
    """Serializer for Transaction model."""
    listing_id = serializers.IntegerField(source='listing.id', read_only=True)
    buyer_id = serializers.IntegerField(source='buyer.id', read_only=True)
    buyer_username = serializers.CharField(source='buyer.user.username', read_only=True)
    seller_id = serializers.IntegerField(source='seller.id', read_only=True)
    seller_username = serializers.CharField(source='seller.user.username', read_only=True)
    
    class Meta:
        model = Transaction
        fields = [
            'id', 'blockchain_transaction_id', 'listing_id',
            'buyer_id', 'buyer_username', 'seller_id', 'seller_username',
            'energy_amount', 'total_price', 'price_per_kwh', 'timestamp',
            'blockchain_tx_hash', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']

