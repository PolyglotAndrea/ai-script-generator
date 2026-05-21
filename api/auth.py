import secrets
import hashlib
from datetime import datetime, timedelta
from typing import Optional, Dict

from config import settings
from models import SubscriptionStatus, UserResponse, QuotaResponse


# In-memory user storage (replace with database in production)
_users: Dict[str, dict] = {}
_tokens: Dict[str, str] = {}  # token -> user_id


def _hash_password(password: str, salt: str = "") -> str:
    """Simple password hashing (use bcrypt in production)"""
    return hashlib.sha256((password + salt + "ai-script-salt").encode()).hexdigest()


def _generate_token() -> str:
    return secrets.token_urlsafe(32)


def _get_tomorrow_0am() -> datetime:
    now = datetime.now()
    tomorrow = now + timedelta(days=1)
    return tomorrow.replace(hour=0, minute=0, second=0, microsecond=0)


def register_user(username: str, password: str) -> Optional[UserResponse]:
    """Register a new user"""
    # Check if username exists
    for user in _users.values():
        if user["username"] == username:
            return None

    user_id = secrets.token_hex(16)
    now = datetime.now()

    _users[user_id] = {
        "id": user_id,
        "username": username,
        "password_hash": _hash_password(password),
        "subscription_status": SubscriptionStatus.FREE,
        "subscription_expires_at": None,
        "daily_quota_used": 0,
        "daily_quota_reset_at": _get_tomorrow_0am(),
        "created_at": now,
    }

    return _user_to_response(_users[user_id])


def login_user(username: str, password: str) -> Optional[str]:
    """Login and return token"""
    password_hash = _hash_password(password)

    for user_id, user in _users.items():
        if user["username"] == username and user["password_hash"] == password_hash:
            token = _generate_token()
            _tokens[token] = user_id
            return token

    return None


def get_user_by_token(token: str) -> Optional[dict]:
    """Get user by auth token"""
    user_id = _tokens.get(token)
    if not user_id:
        return None
    return _users.get(user_id)


def _user_to_response(user: dict) -> UserResponse:
    """Convert user dict to response model"""
    quota_total = (
        settings.paid_daily_quota
        if user["subscription_status"] != SubscriptionStatus.FREE
        else settings.free_daily_quota
    )
    return UserResponse(
        id=user["id"],
        username=user["username"],
        subscription_status=user["subscription_status"],
        daily_quota_used=user["daily_quota_used"],
        daily_quota_total=quota_total,
        daily_quota_reset_at=user["daily_quota_reset_at"],
        created_at=user["created_at"],
    )


def get_current_user(token: str) -> Optional[UserResponse]:
    """Get current user from token"""
    user = get_user_by_token(token)
    if not user:
        return None
    return _user_to_response(user)


def get_quota_info(token: str) -> Optional[QuotaResponse]:
    """Get user's quota information"""
    user = get_user_by_token(token)
    if not user:
        return None

    # Reset quota if needed
    _reset_quota_if_needed(user)

    quota_total = (
        settings.paid_daily_quota
        if user["subscription_status"] != SubscriptionStatus.FREE
        else settings.free_daily_quota
    )

    return QuotaResponse(
        daily_quota_used=user["daily_quota_used"],
        daily_quota_total=quota_total,
        daily_quota_remaining=quota_total - user["daily_quota_used"],
        daily_quota_reset_at=user["daily_quota_reset_at"],
        subscription_status=user["subscription_status"],
    )


def _reset_quota_if_needed(user: dict) -> bool:
    """Reset daily quota if it's a new day. Returns True if reset."""
    now = datetime.now()
    if now >= user["daily_quota_reset_at"]:
        user["daily_quota_used"] = 0
        user["daily_quota_reset_at"] = _get_tomorrow_0am()
        return True
    return False


def consume_quota(token: str) -> bool:
    """Consume one quota. Returns True if successful."""
    user = get_user_by_token(token)
    if not user:
        return False

    # Reset if needed
    _reset_quota_if_needed(user)

    quota_total = (
        settings.paid_daily_quota
        if user["subscription_status"] != SubscriptionStatus.FREE
        else settings.free_daily_quota
    )

    if user["daily_quota_used"] >= quota_total:
        return False

    user["daily_quota_used"] += 1
    return True


def upgrade_subscription(token: str, plan: str, expires_at: datetime) -> bool:
    """Upgrade user subscription"""
    user = get_user_by_token(token)
    if not user:
        return False

    user["subscription_status"] = SubscriptionStatus.PAID
    user["subscription_expires_at"] = expires_at
    return True


# Demo users for testing
def _init_demo_users():
    """Initialize demo users"""
    demo_user = {
        "id": "demo_user_001",
        "username": "demo",
        "password_hash": _hash_password("demo123"),
        "subscription_status": SubscriptionStatus.FREE,
        "subscription_expires_at": None,
        "daily_quota_used": 0,
        "daily_quota_reset_at": _get_tomorrow_0am(),
        "created_at": datetime.now(),
    }
    _users["demo_user_001"] = demo_user

    # Create a demo token
    demo_token = "demo_token_for_testing_only"
    _tokens[demo_token] = "demo_user_001"


_init_demo_users()
