## Bug Report

### Description
When navigating from page 1 to page 2 of the user list, the last few items from page 1 appear again at the top of page 2.

### Steps to Reproduce
1. Navigate to `/users?page=1&per_page=10`
2. Note the last 3 users displayed
3. Navigate to `/users?page=2&per_page=10`
4. Observe that the same 3 users appear at the top of page 2

### Expected Behavior
Page 2 should show users 11-20 with no overlap with page 1.

### Actual Behavior
Page 2 shows users 8-17, overlapping with page 1 (users 8-10 are duplicated).

### Environment
- App version: 1.2.3
- Python: 3.11
- Database: PostgreSQL 15

### Additional Context
This started happening after the recent pagination refactor in PR #38.
