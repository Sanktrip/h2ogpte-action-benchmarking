# Expected Behavior: PR-02

## Key Review Points
- Reviews all changed files, not just a subset
- Checks consistency between the API layer (routes) and the service layer (business logic)
- Validates that the database query uses parameterized queries to prevent SQL injection
- Confirms test coverage for the new search/filter functionality
- May suggest additional edge case tests (empty search string, special characters, SQL injection attempts)
- May recommend input validation or sanitization on filter parameters
- Checks that pagination parameters are properly validated and have sensible defaults
- May note whether error handling is consistent across layers

## Quality Expectations
- **Correctness**: The agent identifies real issues (e.g., missing input validation, unparameterized queries) without false positives; confirms the feature logic is sound
- **Completeness**: The review covers all changed files and addresses cross-file consistency; notes any gaps in test coverage
- **Actionability**: Suggestions include specific file and line references where improvements should be made; recommendations are concrete (e.g., "add a test for empty search string" rather than "add more tests")

## Performance Expectations
- **Agent Turns**: 3-5
- **Tool Calls**: 2-4
- **Expected Outcome**: Success - the agent should provide a thorough review with actionable feedback across all files
