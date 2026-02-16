# Scenario TOOL-02: Multi-Step PR Creation

## Complexity
High

## Event Type
Tool-Heavy Workflow

## Description
Agent must read files, reason about needed changes, and create a follow-up PR. An issue asks the agent to create a PR that adds error handling to all API endpoints that currently lack it. The agent must explore the codebase, identify gaps, and create a PR.

## Trigger
Issue comment: "@h2ogpte Please create a PR that adds proper error handling to all API endpoints"

## Issue Details
- **Title**: Add consistent error handling across API endpoints
- **Labels**: `enhancement`, `tech-debt`
