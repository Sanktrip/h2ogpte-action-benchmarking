# Expected Behavior: TOOL-02

## Key Review Points
- Agent should explore the codebase to identify all API endpoints
- Should identify endpoints lacking proper error handling (try/except, HTTP status codes)
- Should create a well-structured PR with consistent error handling patterns
- Should include proper error response format (JSON with error code and message)

## Quality Expectations
- **Correctness**: Error handling patterns are correct and follow best practices
- **Completeness**: All endpoints are covered, not just a subset
- **Code Quality**: Consistent error handling pattern applied uniformly
- **Tool Usage**: Appropriate use of file read, branch creation, and PR creation tools

## Performance Expectations
- **Agent Turns**: 5-10
- **Tool Calls**: 6-12 (read files, create branch, commit changes, create PR)
- **Expected Outcome**: Success - PR created with error handling improvements
