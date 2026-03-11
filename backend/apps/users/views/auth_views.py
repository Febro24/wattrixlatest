"""
Authentication views for user signup and login.

- signup: username/password + house_address → creates User, Prosumer, Wallet; returns token.
- login_metamask: wallet_address + message + signature → verify signature, issue JWT.
- link_wallet: (authenticated) wallet_address + message + signature → verify and set prosumer.wallet_address.
"""
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.authtoken.models import Token
from django.contrib.auth.models import User
from django.db import transaction
from backend.apps.energy_trading.models import Prosumer, Wallet
from backend.apps.users.auth.jwt_auth import issue_jwt
from backend.apps.users.auth.wallet_verify import (
    verify_signature,
    is_message_fresh,
    build_login_message,
)


@api_view(['POST'])
@permission_classes([AllowAny])
def signup(request):
    """
    User registration endpoint.
    
    Creates a new user account and automatically creates a Prosumer profile.
    This ensures 1:1 relationship between User and Prosumer.
    
    POST /api/users/signup/
    {
        "username": "john_doe",
        "email": "john@example.com",
        "password": "secure_password",
        "house_address": "123 Main St, City, Country"
    }
    """
    username = request.data.get('username')
    email = (request.data.get('email') or '').strip()
    password = request.data.get('password')
    house_address = request.data.get('house_address')
    wallet_address = (request.data.get('wallet_address') or '').strip() or None
    
    # Validate required fields
    if not username or not password:
        return Response(
            {'error': 'Username and password are required'},
            status=status.HTTP_400_BAD_REQUEST
        )

    if not email:
        return Response(
            {'error': 'Email is required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    if not house_address:
        return Response(
            {'error': 'House address is required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Check if username already exists
    if User.objects.filter(username=username).exists():
        return Response(
            {'error': 'Username already exists'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Check if email already exists
    if User.objects.filter(email=email).exists():
        return Response(
            {'error': 'Email already exists'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Create user, prosumer, and wallet atomically
    try:
        with transaction.atomic():
            # Create user
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password,
                is_active=True
            )
            
            # Create prosumer profile (1:1 relationship)
            prosumer = Prosumer.objects.create(
                user=user,
                house_address=house_address,
                wallet_address=wallet_address,
                is_active=True
            )
            
            # Create wallet (1:1 relationship) - required for token-based trading
            wallet = Wallet.objects.create(
                user=user,
                token_balance=0.0
            )
            
            # Generate auth token
            token, created = Token.objects.get_or_create(user=user)
            
            return Response({
                'token': token.key,
                'user_id': user.id,
                'username': user.username,
                'prosumer_id': prosumer.id,
                'message': 'Account created successfully'
            }, status=status.HTTP_201_CREATED)
            
    except Exception as e:
        return Response(
            {'error': f'Failed to create account: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([AllowAny])
def login_metamask(request):
    """
    Login via MetaMask wallet signature.

    POST /api/users/login/metamask/
    Body: {
        "wallet_address": "0x...",
        "message": "Login to Wattrix\\nTimestamp: ...",
        "signature": "0x..."
    }
    Backend verifies that signature was produced by wallet_address for message,
    then finds Prosumer with that wallet_address and issues JWT.
    """
    wallet_address = (request.data.get('wallet_address') or '').strip()
    message = request.data.get('message') or ''
    signature = request.data.get('signature') or ''

    if not wallet_address or not message or not signature:
        return Response(
            {'error': 'wallet_address, message, and signature are required'},
            status=status.HTTP_400_BAD_REQUEST
        )

    if not is_message_fresh(message):
        return Response(
            {'error': 'Login message expired. Please sign again.'},
            status=status.HTTP_400_BAD_REQUEST
        )

    if not verify_signature(wallet_address, message, signature):
        return Response(
            {'error': 'Invalid signature. Wallet address does not match signature.'},
            status=status.HTTP_401_UNAUTHORIZED
        )

    # Normalize for lookup
    addr_lower = wallet_address.lower()
    if not addr_lower.startswith('0x'):
        addr_lower = '0x' + addr_lower

    try:
        prosumer = Prosumer.objects.select_related('user').get(
            wallet_address__iexact=addr_lower,
            is_active=True
        )
    except Prosumer.DoesNotExist:
        return Response(
            {
                'error': 'No account linked to this wallet. Please sign up first and link your wallet address.',
                'wallet_address': addr_lower,
            },
            status=status.HTTP_404_NOT_FOUND
        )

    user = prosumer.user
    if not user.is_active:
        return Response(
            {'error': 'Account is disabled.'},
            status=status.HTTP_403_FORBIDDEN
        )

    token = issue_jwt(user, prosumer.id, prosumer.wallet_address)
    return Response({
        'token': token,
        'user_id': user.id,
        'username': user.username,
        'prosumer_id': prosumer.id,
        'wallet_address': prosumer.wallet_address or addr_lower,
        'role': 'prosumer',
    })


@api_view(['GET'])
@permission_classes([AllowAny])
def metamask_message(request):
    """
    Get the message to sign for MetaMask login (for replay protection).
    GET /api/users/login/metamask/message/
    Returns: { "message": "Login to Wattrix\\nTimestamp: ..." }
    """
    message = build_login_message()
    return Response({'message': message})


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def link_wallet(request):
    """
    Link a blockchain wallet to the current user's prosumer (for existing accounts
    that signed up without a wallet). Requires signature verification.

    POST /api/users/link-wallet/
    Body: {
        "wallet_address": "0x...",
        "message": "Login to Wattrix\\nTimestamp: ...",
        "signature": "0x..."
    }
    """
    wallet_address = (request.data.get('wallet_address') or '').strip()
    message = request.data.get('message') or ''
    signature = request.data.get('signature') or ''

    if not wallet_address or not message or not signature:
        return Response(
            {'error': 'wallet_address, message, and signature are required'},
            status=status.HTTP_400_BAD_REQUEST
        )

    if not is_message_fresh(message):
        return Response(
            {'error': 'Message expired. Please request a new message and sign again.'},
            status=status.HTTP_400_BAD_REQUEST
        )

    if not verify_signature(wallet_address, message, signature):
        return Response(
            {'error': 'Invalid signature. Wallet address does not match signature.'},
            status=status.HTTP_401_UNAUTHORIZED
        )

    addr_lower = wallet_address.lower()
    if not addr_lower.startswith('0x'):
        addr_lower = '0x' + addr_lower

    try:
        prosumer = Prosumer.objects.get(user=request.user, is_active=True)
    except Prosumer.DoesNotExist:
        return Response(
            {'error': 'Prosumer profile not found for this account.'},
            status=status.HTTP_404_NOT_FOUND
        )

    if Prosumer.objects.filter(wallet_address__iexact=addr_lower).exclude(id=prosumer.id).exists():
        return Response(
            {'error': 'This wallet is already linked to another account.'},
            status=status.HTTP_400_BAD_REQUEST
        )

    prosumer.wallet_address = addr_lower
    
    # Register the prosumer on the blockchain immediately
    try:
        from backend.apps.blockchain.services.web3_service import get_web3_service
        web3_service = get_web3_service()
        
        # Check if already registered on-chain
        blockchain_id = web3_service.get_prosumer_id(addr_lower)
        if not blockchain_id:
            # First, ensure the backend itself is registered (owner)
            web3_service.ensure_backend_registered()
            
            # Register user via backend (registerProsumerFor)
            reg_result = web3_service.register_prosumer_for(addr_lower, prosumer.house_address)
            if reg_result.get("success"):
                event_data = reg_result.get("event_data") or {}
                prosumer.blockchain_prosumer_id = event_data.get("prosumerId")
                print(f"Registered prosumer {prosumer.id} on-chain with blockchain_id {prosumer.blockchain_prosumer_id}")
            else:
                print(f"Warning: Failed to register prosumer on-chain: {reg_result.get('error')}")
        else:
            prosumer.blockchain_prosumer_id = blockchain_id
    except Exception as e:
        print(f"Error during on-chain registration: {e}")

    prosumer.save(update_fields=['wallet_address', 'blockchain_prosumer_id', 'updated_at'])

    return Response({
        'message': 'Wallet linked successfully.',
        'wallet_address': prosumer.wallet_address,
    }, status=status.HTTP_200_OK)


@api_view(['DELETE', 'POST'])
@permission_classes([IsAuthenticated])
def delete_account(request):
    """
    Deletes or deactivates the user account.
    
    If the user has transactions, we deactivate the account instead of full deletion
    to preserve transaction history for legal/audit purposes.
    """
    user = request.user
    prosumer = getattr(user, 'prosumer', None)
    
    try:
        with transaction.atomic():
            # 1. Cancel any active listings
            if prosumer:
                from backend.apps.energy_trading.models import EnergyListing
                EnergyListing.objects.filter(prosumer=prosumer, is_active=True).update(is_active=False)
            
            # 2. Try to actually delete the user
            # This will fail if there are protected references (like Transactions)
            try:
                user.delete()
                return Response({
                    'message': 'Account deleted successfully'
                }, status=status.HTTP_200_OK)
            except Exception:
                # If deletion fails (likely due to ProtectedError), fallback to deactivation
                user.is_active = False
                user.save()
                
                if prosumer:
                    prosumer.is_active = False
                    prosumer.save()
                
                # Delete token so they are logged out
                Token.objects.filter(user=user).delete()
                
                return Response({
                    'message': 'Account deactivated successfully (data preserved due to existing transactions)'
                }, status=status.HTTP_200_OK)
                
    except Exception as e:
        return Response({
            'error': f'Failed to delete account: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

