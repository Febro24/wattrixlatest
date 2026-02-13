"""
Authentication views for user signup and login.
"""
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.authtoken.models import Token
from django.contrib.auth.models import User
from django.db import transaction
from backend.apps.energy_trading.models import Prosumer, Wallet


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
    email = request.data.get('email')
    password = request.data.get('password')
    house_address = request.data.get('house_address')
    
    # Validate required fields
    if not username or not password:
        return Response(
            {'error': 'Username and password are required'},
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
    
    # Check if email already exists (if provided)
    if email and User.objects.filter(email=email).exists():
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
                email=email or f"{username}@wattrix.local",
                password=password,
                is_active=True
            )
            
            # Create prosumer profile (1:1 relationship)
            prosumer = Prosumer.objects.create(
                user=user,
                house_address=house_address,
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
