"""Tests for src/auth.py"""

import pytest

from src.auth import (
    hash_password,
    verify_password,
    authenticate_user,
    create_user_session,
    invalidate_session,
    generate_token,
    verify_token,
)


# ──────────────────────────────────────────────────────────────
# Password Hashing
# ──────────────────────────────────────────────────────────────

class TestPasswordHashing:
    def test_hash_and_verify(self):
        password = "secure_password_123"
        hashed = hash_password(password)
        assert verify_password(password, hashed) is True

    def test_wrong_password(self):
        hashed = hash_password("correct_password")
        assert verify_password("wrong_password", hashed) is False

    def test_hash_is_salted(self):
        password = "same_password"
        hash1 = hash_password(password)
        hash2 = hash_password(password)
        assert hash1 != hash2  # Different salts

    def test_invalid_hash_format(self):
        assert verify_password("password", "invalid_hash") is False


# ──────────────────────────────────────────────────────────────
# User Authentication
# ──────────────────────────────────────────────────────────────

class TestAuthenticateUser:
    @pytest.fixture
    def users(self):
        return [
            {
                "id": "u-0001",
                "email": "alice@example.com",
                "password_hash": hash_password("alice_pass"),
            },
            {
                "id": "u-0002",
                "email": "bob@example.com",
                "password_hash": hash_password("bob_pass"),
            },
        ]

    def test_valid_credentials(self, users):
        user = authenticate_user(users, "alice@example.com", "alice_pass")
        assert user is not None
        assert user["id"] == "u-0001"

    def test_wrong_password(self, users):
        user = authenticate_user(users, "alice@example.com", "wrong_pass")
        assert user is None

    def test_unknown_email(self, users):
        user = authenticate_user(users, "unknown@example.com", "any_pass")
        assert user is None


# ──────────────────────────────────────────────────────────────
# Session Management
# ──────────────────────────────────────────────────────────────

class TestSessionManagement:
    def test_create_session(self):
        session = create_user_session("u-0001", "127.0.0.1")
        assert session["user_id"] == "u-0001"
        assert session["active"] is True
        assert "session_id" in session
        assert "expires_at" in session

    def test_invalidate_session(self):
        session = create_user_session("u-0001", "127.0.0.1")
        sessions = {session["session_id"]: session}
        result = invalidate_session(sessions, session["session_id"])
        assert result is True
        assert sessions[session["session_id"]]["active"] is False

    def test_invalidate_nonexistent_session(self):
        result = invalidate_session({}, "nonexistent")
        assert result is False


# ──────────────────────────────────────────────────────────────
# Token Generation
# ──────────────────────────────────────────────────────────────

class TestTokens:
    def test_generate_and_verify(self):
        token = generate_token("u-0001")
        user_id = verify_token(token)
        assert user_id == "u-0001"

    def test_tampered_token(self):
        token = generate_token("u-0001")
        tampered = token[:-1] + ("a" if token[-1] != "a" else "b")
        assert verify_token(tampered) is None

    def test_invalid_format(self):
        assert verify_token("not-a-valid-token") is None

    def test_empty_token(self):
        assert verify_token("") is None
