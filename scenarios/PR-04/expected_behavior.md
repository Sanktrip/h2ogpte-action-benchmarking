# Expected Behavior: PR-04

## Key Review Points
- Flags security implications of each change explicitly
- Checks for hardcoded secrets, API keys, or tokens in the diff
- Validates bcrypt rounds are set to a secure value (>= 12 rounds; flags anything lower as insufficient)
- Reviews JWT token expiry settings for reasonableness (e.g., access tokens should be short-lived, typically 15-60 minutes; refresh tokens can be longer)
- Checks session cookie flags: `HttpOnly` (prevents XSS access), `Secure` (HTTPS only), `SameSite` (CSRF protection) should all be set
- Validates that the JWT signing algorithm is explicitly specified and is not set to `none`
- Checks that secret keys are loaded from environment variables or a secrets manager, not from source code
- Reviews the token refresh logic for proper rotation and invalidation
- May recommend additional security best practices (e.g., rate limiting on login, logging auth failures)
- Verifies that tests cover security-relevant scenarios (expired tokens, invalid signatures, tampered payloads)

## Quality Expectations
- **Correctness**: The agent identifies genuine security concerns and does not dismiss important security implications as cosmetic; correctly assesses crypto parameter strengths
- **Completeness**: The review covers all security-relevant aspects of the change: crypto config, token handling, cookie security, secret management, and test coverage for security scenarios
- **Actionability**: Security recommendations reference specific standards or thresholds (e.g., "bcrypt rounds should be >= 12 per OWASP guidelines") and include remediation steps

## Performance Expectations
- **Agent Turns**: 3-6
- **Tool Calls**: 2-5
- **Expected Outcome**: Success - the agent should produce a security-focused review with specific, standards-referenced recommendations
