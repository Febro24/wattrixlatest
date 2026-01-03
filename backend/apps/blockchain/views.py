"""
API views for blockchain operations.
"""
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.contrib.auth.models import User
from backend.apps.energy_trading.models import Prosumer
from .services.web3_service import get_web3_service
import logging

logger = logging.getLogger(__name__)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def blockchain_status(request):
    """Check blockchain connection status."""
    try:
        web3_service = get_web3_service()
        is_connected = web3_service.is_connected()
        
        return Response({
            'connected': is_connected,
            'chain_id': web3_service.chain_id,
            'contract_address': web3_service.contract_address,
        })
    except Exception as e:
        logger.error(f"Error checking blockchain status: {e}")
        return Response(
            {'connected': False, 'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_prosumer_blockchain_id(request):
    """Get blockchain prosumer ID for the current user."""
    try:
        user = request.user
        prosumer = Prosumer.objects.filter(user=user).first()
        
        if not prosumer:
            return Response(
                {'error': 'Prosumer not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        if not prosumer.wallet_address:
            return Response(
                {'error': 'Wallet address not set'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        web3_service = get_web3_service()
        blockchain_id = web3_service.get_prosumer_id(prosumer.wallet_address)
        
        return Response({
            'prosumer_id': prosumer.id,
            'blockchain_prosumer_id': blockchain_id,
            'wallet_address': prosumer.wallet_address,
        })
    except Exception as e:
        logger.error(f"Error fetching blockchain prosumer ID: {e}")
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_listing(request, listing_id):
    """Get listing data from blockchain."""
    try:
        web3_service = get_web3_service()
        listing_data = web3_service.get_listing(listing_id)
        
        if not listing_data:
            return Response(
                {'error': 'Listing not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        return Response(listing_data)
    except Exception as e:
        logger.error(f"Error fetching listing: {e}")
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_transaction(request, transaction_id):
    """Get transaction data from blockchain."""
    try:
        web3_service = get_web3_service()
        tx_data = web3_service.get_transaction(transaction_id)
        
        if not tx_data:
            return Response(
                {'error': 'Transaction not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        return Response(tx_data)
    except Exception as e:
        logger.error(f"Error fetching transaction: {e}")
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

