# Expected Behavior: AUTO-01

## Key Review Points
- Agent should automatically detect this is a code review task
- Should analyze the validation logic for completeness (email format, password strength, required fields)
- Should check for proper error response formatting
- May suggest additional validations or edge cases

## Quality Expectations
- **Correctness**: Accurately identifies validation strengths and gaps
- **Completeness**: Reviews all validation rules, not just obvious ones
- **Actionability**: Points to specific lines that could be improved

## Performance Expectations
- **Agent Turns**: 2-4
- **Tool Calls**: 1-3
- **Expected Outcome**: Success - review posted on PR
