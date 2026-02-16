# Scenario TOOL-01: Cross-Reference Issues

## Complexity
Medium

## Event Type
Tool-Heavy Workflow

## Description
Agent must list and read related issues to answer a question about recurring bugs. A new issue asks "Is this related to the pagination bugs we've been seeing?" The agent must search existing issues, read their content, and determine if there's a pattern.

## Trigger
Issue comment: "@h2ogpte Can you check if this is related to any existing issues?"

## Issue Details
- **Title**: Users seeing incorrect item counts on filtered views
- **Labels**: `bug`
- **Related Issues**: Multiple existing issues about pagination and counting
