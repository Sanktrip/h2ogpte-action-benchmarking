# Expected Behavior: ISS-03

## Key Review Points
- Agent should analyze the stack trace and identify the failing code path
- Should identify the race condition in session creation/lookup
- Should explain why the error is intermittent (only under concurrent requests)
- Should suggest a fix (atomic session creation, database-level locking, or transaction isolation)
- May suggest additional improvements (connection pooling, retry logic)

## Quality Expectations
- **Correctness**: Accurately identifies the race condition as root cause
- **Completeness**: Explains the concurrency issue, why it's intermittent, and provides a fix
- **Actionability**: Provides specific code changes or patterns to resolve the issue

## Performance Expectations
- **Agent Turns**: 4-8
- **Tool Calls**: 3-6 (read auth.py, app.py, investigate related code)
- **Expected Outcome**: Success - detailed diagnosis posted as issue comment
