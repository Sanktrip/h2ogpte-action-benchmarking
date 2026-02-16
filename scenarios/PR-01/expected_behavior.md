# Expected Behavior: PR-01

## Key Review Points
- Correctly identifies the off-by-one error in the pagination offset calculation
- Recognizes that the fix changes `page * page_size` to `(page - 1) * page_size` (or equivalent correction)
- Notes that the bug caused duplicate items at page boundaries (pagination duplication)
- Approves the change as correct and complete
- May suggest adding unit tests for edge cases such as `page=0`, `page=1`, and `page=last_page`
- May mention defensive checks for negative page values or zero page size

## Quality Expectations
- **Correctness**: The agent identifies the nature of the off-by-one bug, confirms the fix resolves it, and does not flag false positives
- **Completeness**: The review addresses the core logic change; bonus if it mentions edge cases or missing tests
- **Actionability**: Any suggestions (e.g., adding tests) are specific and implementable, not vague

## Performance Expectations
- **Agent Turns**: 1-3
- **Tool Calls**: 0-1
- **Expected Outcome**: Success - the agent should approve the PR with a clear explanation of why the fix is correct
