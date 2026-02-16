# Expected Behavior: TOOL-01

## Key Review Points
- Agent should use GitHub MCP tools to list repository issues
- Should read and analyze related issues to find commonalities
- Should identify whether the new issue shares root causes with existing ones
- Should provide a summary of related issues and their connection

## Quality Expectations
- **Correctness**: Accurately identifies relationships between issues
- **Completeness**: Finds all relevant related issues, not just the first match
- **Tool Usage**: Efficiently uses list and read operations without unnecessary calls

## Performance Expectations
- **Agent Turns**: 3-5
- **Tool Calls**: 4-8 (list issues, read 2-4 issue bodies, possibly read code)
- **Expected Outcome**: Success - cross-reference analysis posted as comment
