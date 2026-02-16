# Scenario ISS-03: Error Diagnosis

## Complexity
High

## Event Type
Issue Assistance

## Description
A complex error report with stack trace and application logs. The user reports intermittent 500 errors during authentication that only occur under load. The agent must analyze the stack trace, investigate related code, and identify the root cause (a race condition in session management).

## Trigger
Issue comment: "@h2ogpte Can you investigate this error? It's blocking our deployment."

## Issue Details
- **Title**: Intermittent 500 errors during login under load
- **Labels**: `bug`, `priority:high`
- **Body**: See `issue_body.md`
- **Related Code**: `src/auth.py` (session management), `src/app.py` (login endpoint)
