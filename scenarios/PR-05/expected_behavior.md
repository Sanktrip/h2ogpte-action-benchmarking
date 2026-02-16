# Expected Behavior: PR-05

## Key Review Points
- Reviews all three language contexts (TypeScript, Python, YAML) competently
- Checks API contract consistency between frontend and backend:
  - Endpoint URL matches between the fetch call in `notificationService.ts` and the route definition in `notifications.py`
  - Request/response shapes match (field names, types, nesting structure)
  - HTTP methods and status codes are consistent
- Validates TypeScript interfaces/types against the actual JSON response structure from the Python backend
- Identifies any type mismatches (e.g., frontend expects `isRead: boolean` but backend returns `is_read: bool` without field name mapping)
- Validates YAML syntax in the workflow file (proper indentation, valid action references, correct step ordering)
- Checks that the new CI step references the correct test paths and commands
- May note the need for API versioning or schema validation between frontend and backend
- May suggest adding error handling for network failures in the frontend service module

## Quality Expectations
- **Correctness**: The agent identifies real cross-stack issues (API mismatches, type inconsistencies, YAML errors) and demonstrates understanding of each language's conventions
- **Completeness**: The review covers all five changed files and explicitly addresses the integration points between stacks; does not ignore any language context
- **Actionability**: Suggestions specify which file and which layer needs adjustment to resolve mismatches; recommendations account for the conventions of each language (e.g., snake_case in Python vs camelCase in TypeScript)

## Performance Expectations
- **Agent Turns**: 3-5
- **Tool Calls**: 3-5
- **Expected Outcome**: Success - the agent should demonstrate cross-language review competence and catch integration issues that single-language reviews would miss
