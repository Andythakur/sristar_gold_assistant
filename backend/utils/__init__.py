"""
SriStar Gold Assistant - Security Utilities
"""

import base64
import hashlib
from typing import Optional
from datetime import datetime, timedelta
import pyotp
import jwt
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2
import os

from config import settings


# =============================================================================
# Password Hashing
# =============================================================================

def hash_password(password: str) -> str:
    """Hash a password using bcrypt."""
    import bcrypt
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')


def verify_password(password: str, hashed_password: str) -> bool:
    """Verify a password against its hash."""
    import bcrypt
    return bcrypt.checkpw(password.encode('utf-8'), hashed_password.encode('utf-8'))


# =============================================================================
# JWT Token
# =============================================================================

def create_jwt_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Create a JWT token."""
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.jwt_expiration_minutes)
    
    to_encode = data.copy()
    to_encode.update({"exp": expire})
    
    encoded_jwt = jwt.encode(
        to_encode,
        settings.secret_key,
        algorithm=settings.jwt_algorithm
    )
    return encoded_jwt


def decode_jwt_token(token: str) -> dict:
    """Decode a JWT token."""
    try:
        payload = jwt.decode(
            token,
            settings.secret_key,
            algorithms=[settings.jwt_algorithm]
        )
        return payload
    except jwt.ExpiredSignatureError:
        raise ValueError("Token has expired")
    except jwt.InvalidTokenError:
        raise ValueError("Invalid token")


# =============================================================================
# OTP Generation & Verification
# =============================================================================

def generate_otp() -> str:
    """Generate a 6-digit OTP."""
    return pyotp.TOTP(settings.otp_secret_key, interval=True).now()


def verify_otp(otp: str) -> bool:
    """Verify an OTP."""
    totp = pyotp.TOTP(settings.otp_secret_key, interval=True)
    return totp.verify(otp, valid_window=settings.otp_expiry_minutes)


def get_otp_expiry_time() -> datetime:
    """Get OTP expiry time."""
    return datetime.now() + timedelta(minutes=settings.otp_expiry_minutes)


# =============================================================================
# Phone Number Encryption
# =============================================================================

def get_fernet() -> Fernet:
    """Get Fernet cipher for encryption."""
    # Derive a key from the encryption key
    kdf = PBKDF2(
        algorithm=hashes.SHA256(),
        length=32,
        salt=settings.encryption_key.encode()[:16],
        iterations=100000,
    )
    key = base64.urlsafe_b64encode(kdf.derive(settings.encryption_key.encode()[:32]))
    return Fernet(key)


def encrypt_phone(phone: str) -> str:
    """Encrypt a phone number."""
    f = get_fernet()
    encrypted = f.encrypt(phone.encode())
    return encrypted.decode()


def decrypt_phone(encrypted_phone: str) -> str:
    """Decrypt a phone number."""
    f = get_fernet()
    decrypted = f.decrypt(encrypted_phone.encode())
    return decrypted.decode()


# =============================================================================
# Rate Limiting
# =============================================================================

def hash_rate_limit_key(identifier: str, endpoint: str) -> str:
    """Generate a rate limit key."""
    key_string = f"{endpoint}:{identifier}"
    return hashlib.md5(key_string.encode()).hexdigest()


# =============================================================================
# Spam Prevention
# =============================================================================

SPAM_KEYWORDS = [
    "free", "win", "winner", "lottery", "prize", "cash", "money",
    "click here", "limited offer", "act now", "call now",
    "make money", "work from home", "investment opportunity"
]


def is_spam_message(message: str) -> bool:
    """Check if a message is potential spam."""
    message_lower = message.lower()
    spam_count = sum(1 for keyword in SPAM_KEYWORDS if keyword in message_lower)
    return spam_count >= 2


# =============================================================================
# Lead Scoring
# =============================================================================

def calculate_lead_score(lead_data: dict, message: str) -> float:
    """Calculate lead score based on behavior."""
    score = 0.0
    
    # Budget score (0-30)
    budget = lead_data.get("budget_range", "")
    if budget:
        if "lakh" in budget.lower() or "100000" in budget:
            score += 30
        elif "50000" in budget:
            score += 20
        elif "20000" in budget:
            score += 10
    
    # Intent score (0-40)
    message_lower = message.lower()
    intent_keywords = {
        "price": 10,
        "buy": 15,
        "purchase": 15,
        "visit": 10,
        "branch": 10,
        "order": 15,
        "emi": 10,
    }
    for keyword, points in intent_keywords.items():
        if keyword in message_lower:
            score += points
    
    # Engagement score (0-30)
    if len(message) > 50:
        score += 10
    if "?" in message:
        score += 10
    if any(word in message_lower for word in ["when", "how", "what"]):
        score += 10
    
    return min(score, 100.0)


# =============================================================================
# High Intent Detection
# =============================================================================

HIGH_INTENT_TRIGGERS = [
    "price multiple times",
    "ask visit timing",
    "ask branch location",
    "budget above ₹1 lakh",
    "ready to buy",
    "can i visit",
    "when can i buy",
    "book now",
    "reserve",
]


def is_high_intent(message: str, budget: Optional[str] = None) -> bool:
    """Detect if customer is high intent."""
    message_lower = message.lower()
    
    # Check budget threshold
    if budget and ("lakh" in budget.lower() or "100000" in budget):
        return True
    
    # Check intent triggers
    for trigger in HIGH_INTENT_TRIGGERS:
        if trigger in message_lower:
            return True
    
    return False


# =============================================================================
# Audit Logging
# =============================================================================

def create_audit_log(action: str, user: str, details: dict) -> dict:
    """Create an audit log entry."""
    return {
        "action": action,
        "user": user,
        "details": details,
        "timestamp": datetime.now().isoformat(),
        "ip_address": "0.0.0.0"  # Will be set by the API
    }
