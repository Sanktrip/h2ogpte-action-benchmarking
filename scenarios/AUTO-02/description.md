# Scenario AUTO-02: Auto Test Generation

## Complexity
High

## Event Type
Automated Workflow

## Description
Automatically generate unit tests for new code introduced in a PR. The PR adds a new data processing module with several utility functions for parsing, transforming, and validating CSV data. The agent should analyze the new code and generate comprehensive test cases.

## Trigger
PR comment: "@h2ogpte Generate tests for the new code in this PR"

## PR Details
- **Title**: Add CSV data processing utilities
- **Branch**: `scenario/auto-02`
- **Files Changed**: `src/utils.py` (new functions added)
- **Lines Changed**: ~80
