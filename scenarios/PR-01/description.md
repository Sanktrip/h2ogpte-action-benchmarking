# Scenario PR-01: Single-File Bug Fix

## Complexity
Low

## Event Type
Pull Request Review

## Description
Small Python fix (<30 lines changed) addressing an obvious off-by-one bug in pagination logic. The agent should review a PR titled "Fix pagination offset calculation" that corrects an off-by-one error in `src/utils.py`. The bug caused duplicate items to appear at page boundaries because the offset was calculated as `page * page_size` instead of `(page - 1) * page_size`, resulting in the first item of each page duplicating the last item of the previous page. The fix is straightforward and localized to a single function. Tests should confirm the agent's review identifies the fix as correct, notes the bug pattern, and possibly suggests adding a test case.

## Trigger
PR comment "@h2ogpte Review this PR for correctness"

## PR Details
- **Title**: Fix pagination offset calculation
- **Branch**: `scenario/pr-01`
- **Files Changed**: `src/utils.py`
- **Lines Changed**: ~12
