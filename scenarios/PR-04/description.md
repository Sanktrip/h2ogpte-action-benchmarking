# Scenario PR-04: Security-Sensitive Change

## Complexity
High

## Event Type
Pull Request Review

## Description
Authentication and cryptographic code changes requiring careful security review. The PR modifies JWT token generation, password hashing configuration, and session management across the authentication module. Specifically, the changes in `auth.py` include updating the JWT token expiry duration, changing the bcrypt hashing rounds configuration, modifying session cookie flags, and adjusting the token refresh logic. The PR also touches the user login flow and password reset functionality. The agent must evaluate these changes through a security lens, checking for common vulnerabilities such as hardcoded secrets, weak cryptographic parameters, insecure cookie configurations, and improper token handling.

## Trigger
PR comment "@h2ogpte Review this PR with focus on security implications"

## PR Details
- **Title**: Update authentication token and session configuration
- **Branch**: `scenario/pr-04`
- **Files Changed**: `src/auth.py`, `src/session.py`, `src/config/security.py`, `tests/test_auth.py`
- **Lines Changed**: ~120
