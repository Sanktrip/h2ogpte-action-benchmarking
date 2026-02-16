# Scenario PR-05: Cross-Language PR

## Complexity
Medium

## Event Type
Pull Request Review

## Description
Changes spanning three languages and technology stacks: TypeScript (React frontend), Python (Flask backend), and YAML (GitHub Actions workflow). The PR adds a new notification feature to the application. On the frontend, a new React component (`NotificationBell.tsx`) is added along with a TypeScript service module for fetching notifications from the API. On the backend, a new Flask endpoint (`GET /api/notifications`) is added with service logic for retrieving and marking notifications as read. The GitHub Actions workflow YAML is updated to include a new CI step that runs the notification-related tests. The agent must review across all three language contexts, verify that the API contract between frontend and backend is consistent (matching endpoints, request/response shapes, and status codes), validate YAML syntax, and identify any type mismatches between the TypeScript interfaces and the Python response format.

## Trigger
PR comment "@h2ogpte Review this cross-stack feature PR"

## PR Details
- **Title**: Add notification bell feature with backend API and CI update
- **Branch**: `scenario/pr-05`
- **Files Changed**: `frontend/src/components/NotificationBell.tsx`, `frontend/src/services/notificationService.ts`, `backend/src/routes/notifications.py`, `backend/src/services/notification_service.py`, `.github/workflows/ci.yml`
- **Lines Changed**: ~200
