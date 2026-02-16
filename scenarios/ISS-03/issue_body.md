## Bug Report

### Description
We're seeing intermittent HTTP 500 errors on the `/auth/login` endpoint. The errors only appear under load (>50 concurrent users) and are not reproducible with single requests.

### Stack Trace
```python
Traceback (most recent call last):
  File "src/app.py", line 87, in login_handler
    session = create_user_session(user_id, request.client_ip)
  File "src/auth.py", line 142, in create_user_session
    existing = get_active_session(user_id)
  File "src/auth.py", line 128, in get_active_session
    return db.sessions.find_one({"user_id": user_id, "active": True})
  File "src/auth.py", line 145, in create_user_session
    db.sessions.insert_one(new_session)
pymongo.errors.DuplicateKeyError: E11000 duplicate key error collection: app.sessions index: user_id_active_1 dup key: { user_id: "u-4521", active: true }
```

### Logs
```
2026-02-15T10:32:01Z [INFO] Login request from user u-4521 (IP: 10.0.1.42)
2026-02-15T10:32:01Z [INFO] Login request from user u-4521 (IP: 10.0.1.43)
2026-02-15T10:32:01Z [DEBUG] No active session found for u-4521
2026-02-15T10:32:01Z [DEBUG] No active session found for u-4521
2026-02-15T10:32:01Z [DEBUG] Creating new session for u-4521
2026-02-15T10:32:01Z [DEBUG] Creating new session for u-4521
2026-02-15T10:32:01Z [INFO] Session created: sess-a1b2c3
2026-02-15T10:32:01Z [ERROR] DuplicateKeyError creating session for u-4521
```

### Environment
- App version: 1.2.3
- Python: 3.11
- MongoDB: 6.0
- Load balancer: 2 app instances behind nginx

### Frequency
Approximately 2-3% of login attempts fail during peak hours (50+ concurrent users).
