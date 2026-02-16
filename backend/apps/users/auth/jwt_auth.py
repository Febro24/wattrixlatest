"""
JWT authentication for Wattrix API.

- Issues JWT on MetaMask login (wallet signature verification).
- Validates Bearer token and sets request.user from JWT payload.
"""
import jwt
from datetime import datetime, timedelta
from django.conf import settings
from django.contrib.auth import get_user_model
from rest_framework import authentication, exceptions

User = get_user_model()

JWT_SECRET = getattr(settings, 'JWT_SECRET_KEY', settings.SECRET_KEY)
JWT_ALGORITHM = getattr(settings, 'JWT_ALGORITHM', 'HS256')
JWT_EXPIRY_HOURS = getattr(settings, 'JWT_EXPIRY_HOURS', 24)


def issue_jwt(user, prosumer_id, wallet_address):
    """
    Issue a JWT for an authenticated user (prosumer).
    Payload: user_id, prosumer_id, wallet_address, role, exp, iat.
    """
    now = datetime.utcnow()
    payload = {
        'user_id': user.id,
        'prosumer_id': prosumer_id,
        'wallet_address': (wallet_address or '').lower(),
        'role': 'prosumer',
        'iat': now,
        'exp': now + timedelta(hours=JWT_EXPIRY_HOURS),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


def decode_jwt(token):
    """Decode and validate JWT; return payload or None."""
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None


class JWTAuthentication(authentication.BaseAuthentication):
    """
    DRF authentication class: Authorization: Bearer <jwt>.
    Sets request.user from JWT payload (user_id).
    """
    keyword = 'Bearer'

    def authenticate(self, request):
        auth_header = request.META.get('HTTP_AUTHORIZATION')
        if not auth_header or not auth_header.startswith(self.keyword + ' '):
            return None

        token = auth_header[len(self.keyword) + 1:].strip()
        if not token:
            return None

        payload = decode_jwt(token)
        if not payload:
            raise exceptions.AuthenticationFailed('Invalid or expired token')

        user_id = payload.get('user_id')
        if not user_id:
            raise exceptions.AuthenticationFailed('Invalid token payload')

        try:
            user = User.objects.get(pk=user_id, is_active=True)
        except User.DoesNotExist:
            raise exceptions.AuthenticationFailed('User not found')

        return (user, token)
