# Expected Behavior: AUTO-03

## Key Review Points
- Agent should identify all new and modified API endpoints
- Should generate documentation including: endpoint URL, HTTP method, request/response schemas, authentication requirements, example requests/responses
- Should note any breaking changes to existing endpoints
- Documentation should be in a consistent format (e.g., OpenAPI-style or markdown)

## Quality Expectations
- **Correctness**: Accurately describes endpoint behavior, parameters, and responses
- **Completeness**: Documents all new endpoints and significant modifications
- **Actionability**: Documentation is ready to use or integrate into existing docs

## Performance Expectations
- **Agent Turns**: 3-6
- **Tool Calls**: 2-5 (read changed files, check existing docs)
- **Expected Outcome**: Success - documentation posted as PR comment
