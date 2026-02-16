# Expected Behavior: AUTO-02

## Key Review Points
- Agent should read the new code to understand function signatures and behavior
- Should generate tests covering happy path, edge cases, and error conditions
- Tests should be properly structured (arrange-act-assert pattern)
- Should use pytest conventions and fixtures where appropriate
- Should cover: empty input, malformed CSV, missing columns, type coercion errors

## Quality Expectations
- **Correctness**: Generated tests should be syntactically valid and logically sound
- **Completeness**: Cover all public functions with multiple test cases each
- **Code Quality**: Follow pytest best practices, use descriptive test names

## Performance Expectations
- **Agent Turns**: 4-8
- **Tool Calls**: 3-6 (read source files, possibly check existing tests)
- **Expected Outcome**: Success - test code posted as PR comment or committed
