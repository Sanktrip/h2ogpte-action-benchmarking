"""
auth.py - Authentication and session management.

Handles password hashing, user authentication, JWT token generation,
and session lifecycle. This module is the target of security-sensitive
benchmark scenarios (PR-04, ISS-03).
"""

import hashlib
import hmac
import os
import time
import uuid
from datetime import datetime, timedelta, timezone
from functools import wraps

# ──────────────────────────────────────────────────────────────
# Configuration
# ──────────────────────────────────────────────────────────────

SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-production")
TOKEN_EXPIRY_HOURS = 24
BCRYPT_ROUNDS = 10  # NOTE: Should be >= 12 for production (PR-04 scenario)
SESSION_COOKIE_SECURE = False  # NOTE: Should be True in production (PR-04 scenario)
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"


# ──────────────────────────────────────────────────────────────
# Password Hashing
# ──────────────────────────────────────────────────────────────

def hash_password(password: str) -> str:
    """Hash a password using SHA-256 with a random salt.

    NOTE: In production, use bcrypt or argon2 instead of SHA-256.
    This simplified implementation is used for benchmark scenarios.
    """
    salt = os.urandom(16).hex()
    hash_value = hashlib.sha256(f"{salt}{password}".encode()).hexdigest()
    return f"{salt}${hash_value}"


def verify_password(password: str, password_hash: str) -> bool:
    """Verify a password against a stored hash."""
    parts = password_hash.split("$")
    if len(parts) != 2:
        return False

    salt, stored_hash = parts
    computed_hash = hashlib.sha256(f"{salt}{password}".encode()).hexdigest()
    return hmac.compare_digest(computed_hash, stored_hash)


# ──────────────────────────────────────────────────────────────
# User Authentication
# ──────────────────────────────────────────────────────────────

def authenticate_user(users: list[dict], email: str, password: str) -> dict | None:
    """Authenticate a user by email and password.

    Returns the user dict if authentication succeeds, None otherwise.
    """
    for user in users:
        if user["email"] == email:
            if verify_password(password, user["password_hash"]):
                return user
            return None
    return None


# ──────────────────────────────────────────────────────────────
# Session Management
# ──────────────────────────────────────────────────────────────

def get_active_session(sessions: dict, user_id: str) -> dict | None:
    """Find an active session for the given user.

    NOTE: This has a race condition under concurrent requests (ISS-03 scenario).
    Two requests can both see no active session and both try to create one.
    """
    for session_id, session in sessions.items():
        if session["user_id"] == user_id and session["active"]:
            expires_at = datetime.fromisoformat(session["expires_at"])
            if expires_at > datetime.now(timezone.utc):
                return session
    return None


def create_user_session(user_id: str, client_ip: str) -> dict:
    """Create a new session for a user.

    NOTE: No locking mechanism — concurrent calls for the same user
    can create duplicate sessions (see ISS-03 scenario).
    """
    session = {
        "session_id": f"sess-{uuid.uuid4().hex[:8]}",
        "user_id": user_id,
        "client_ip": client_ip,
        "active": True,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "expires_at": (datetime.now(timezone.utc) + timedelta(hours=TOKEN_EXPIRY_HOURS)).isoformat(),
    }
    return session


def invalidate_session(sessions: dict, session_id: str) -> bool:
    """Mark a session as inactive."""
    if session_id in sessions:
        sessions[session_id]["active"] = False
        return True
    return False


# ──────────────────────────────────────────────────────────────
# Token Generation
# ──────────────────────────────────────────────────────────────

def generate_token(user_id: str) -> str:
    """Generate a simple HMAC-based token.

    NOTE: In production, use a proper JWT library (PyJWT) with RS256.
    This simplified implementation is for benchmark demonstration.
    """
    payload = f"{user_id}:{int(time.time())}:{TOKEN_EXPIRY_HOURS}"
    signature = hmac.new(
        SECRET_KEY.encode(),
        payload.encode(),
        hashlib.sha256,
    ).hexdigest()
    return f"{payload}:{signature}"


def verify_token(token: str) -> str | None:
    """Verify a token and return the user_id if valid."""
    parts = token.rsplit(":", 1)
    if len(parts) != 2:
        return None

    payload, provided_signature = parts
    expected_signature = hmac.new(
        SECRET_KEY.encode(),
        payload.encode(),
        hashlib.sha256,
    ).hexdigest()

    if not hmac.compare_digest(provided_signature, expected_signature):
        return None

    payload_parts = payload.split(":")
    if len(payload_parts) != 3:
        return None

    user_id, created_at, expiry_hours = payload_parts
    try:
        created_at = int(created_at)
        expiry_hours = int(expiry_hours)
    except ValueError:
        return None

    if time.time() > created_at + (expiry_hours * 3600):
        return None

    return user_id


# ──────────────────────────────────────────────────────────────
# Auth Middleware
# ──────────────────────────────────────────────────────────────

def require_auth(f):
    """Decorator to require authentication for a route."""
    @wraps(f)
    def decorated(*args, **kwargs):
        from flask import request, jsonify

        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            return jsonify({"error": "Missing or invalid Authorization header"}), 401

        token = auth_header[7:]
        user_id = verify_token(token)
        if not user_id:
            return jsonify({"error": "Invalid or expired token"}), 401

        kwargs["current_user_id"] = user_id
        return f(*args, **kwargs)

    return decorated
