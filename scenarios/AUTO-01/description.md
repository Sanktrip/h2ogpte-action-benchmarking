# Scenario AUTO-01: Auto PR Review

## Complexity
Medium

## Event Type
Automated Workflow

## Description
Automatic code review triggered when a PR is opened, with no explicit instruction in the PR body. The agent should automatically analyze the diff, identify potential issues, and post a review. The PR adds input validation to an existing API endpoint.

## Trigger
Automatic on PR open (no @mention required)

## PR Details
- **Title**: Add input validation to user registration endpoint
- **Branch**: `scenario/auto-01`
- **Files Changed**: `src/app.py`, `src/utils.py`
- **Lines Changed**: ~45
