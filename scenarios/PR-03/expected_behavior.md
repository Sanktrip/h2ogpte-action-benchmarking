# Expected Behavior: PR-03

## Key Review Points
- Understands the architectural intent of migrating from monolithic handlers to a service-layer pattern
- Reviews changes holistically rather than file-by-file in isolation
- Identifies any breaking changes introduced by the refactor (e.g., changed function signatures, removed public APIs)
- Checks for proper separation of concerns: handlers handle HTTP, services handle business logic, repositories handle data access
- Validates that dependency injection is implemented consistently across all services
- May flag circular dependencies between modules (e.g., services importing from handlers or vice versa)
- Identifies incomplete migration where old patterns (inline DB access in handlers, scattered env var reads) still remain
- Checks that the service registry properly manages lifecycle and dependencies
- Verifies test coverage has been updated to reflect the new architecture (mocking services in handler tests, testing services with mock repositories)
- May suggest interface/protocol definitions if they are missing

## Quality Expectations
- **Correctness**: The agent identifies real architectural issues (circular deps, incomplete migration, broken abstractions) and does not flag valid patterns as problems
- **Completeness**: The review addresses the overall architectural change, not just individual file diffs; covers migration completeness, dependency graph, and test updates
- **Actionability**: Recommendations reference specific files and patterns; suggestions for fixing issues include concrete approaches (e.g., "move this import to avoid circular dependency" rather than "watch out for circular deps")

## Performance Expectations
- **Agent Turns**: 5-8
- **Tool Calls**: 4-8
- **Expected Outcome**: Conditional success - the agent should provide substantive architectural feedback; partial credit if it reviews files individually without connecting them to the larger pattern
