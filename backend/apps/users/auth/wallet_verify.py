"""
MetaMask wallet signature verification.

Verifies that a message was signed by the holder of wallet_address
using Ethereum personal_sign (EIP-191).
"""
import logging
from datetime import datetime, timezone, timedelta

from eth_account import Account
from eth_account.messages import encode_defunct

logger = logging.getLogger(__name__)

# Message valid for 5 minutes (replay protection)
MESSAGE_VALIDITY_SECONDS = 300


def build_login_message(timestamp_iso=None):
    """Build the message the frontend should ask the user to sign."""
    if timestamp_iso is None:
        ts = datetime.now(timezone.utc).isoformat(timespec='seconds')
    else:
        ts = timestamp_iso
    return f"Login to Wattrix\nTimestamp: {ts}"


def verify_signature(wallet_address, message, signature_hex):
    """
    Verify that signature was produced by wallet_address for the given message.

    Args:
        wallet_address: Expected signer (checksum or lowercase).
        message: Plain text message that was signed (same as build_login_message).
        signature_hex: Hex string of the signature (0x-prefixed or not).

    Returns:
        True if the signature recovers to the given wallet_address.
    """
    if not wallet_address or not message or not signature_hex:
        return False

    try:
        # Normalize address for comparison
        wallet_address = wallet_address.strip()
        if wallet_address.startswith('0x'):
            wallet_address = wallet_address[2:].lower()
        else:
            wallet_address = wallet_address.lower()
        wallet_address = '0x' + wallet_address

        # Decode signature (MetaMask returns hex with 0x)
        if signature_hex.startswith('0x'):
            signature_hex = signature_hex[2:]
        signature_bytes = bytes.fromhex(signature_hex)

        # EIP-191: encode_defunct adds the prefix expected by personal_sign
        message_encoded = encode_defunct(text=message)
        recovered = Account.recover_message(message_encoded, signature=signature_bytes)
        recovered_normalized = recovered.lower()

        return recovered_normalized == wallet_address.lower()
    except Exception as e:
        logger.warning("Signature verification failed: %s", e)
        return False


def parse_message_timestamp(message):
    """
    Extract timestamp from login message for replay check.
    Expected format: "Login to Wattrix\nTimestamp: 2025-02-13T12:00:00+00:00"
    """
    try:
        if 'Timestamp:' not in message:
            return None
        ts_str = message.split('Timestamp:')[-1].strip()
        return datetime.fromisoformat(ts_str.replace('Z', '+00:00'))
    except (ValueError, IndexError):
        return None


def is_message_fresh(message):
    """Check that message timestamp is within MESSAGE_VALIDITY_SECONDS."""
    ts = parse_message_timestamp(message)
    if ts is None:
        return False
    now = datetime.now(timezone.utc)
    if ts.tzinfo is None:
        ts = ts.replace(tzinfo=timezone.utc)
    return abs((now - ts).total_seconds()) <= MESSAGE_VALIDITY_SECONDS
