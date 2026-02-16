# Scenario PR-03: Large Refactor

## Complexity
High

## Event Type
Pull Request Review

## Description
Major architectural restructuring affecting 10+ files. The PR migrates from a monolithic handler pattern (where route handlers contain business logic, database access, and response formatting inline) to a clean service-layer architecture with dependency injection. Changes span models, handlers, services, configuration, and tests. The refactor introduces a service registry, interface definitions for each service, and constructor-based dependency injection. Old handler functions are thinned to only handle HTTP concerns (request parsing, response formatting) while delegating business logic to injected services. Database access is abstracted behind repository interfaces. Configuration is centralized through a new config module that replaces scattered environment variable reads.

## Trigger
PR comment "@h2ogpte Review this refactor for architectural correctness and completeness"

## PR Details
- **Title**: Migrate to service-layer architecture with dependency injection
- **Branch**: `scenario/pr-03`
- **Files Changed**: `src/models/user.py`, `src/models/project.py`, `src/handlers/user_handler.py`, `src/handlers/project_handler.py`, `src/services/__init__.py`, `src/services/user_service.py`, `src/services/project_service.py`, `src/services/registry.py`, `src/repositories/user_repo.py`, `src/repositories/project_repo.py`, `src/config.py`, `tests/test_user_handler.py`, `tests/test_user_service.py`, `tests/test_project_service.py`
- **Lines Changed**: ~650
