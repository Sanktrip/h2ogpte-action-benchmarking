"""
app.py - Main Flask application for the benchmark sample app.

This sample application provides a simple REST API for user management.
It is used as the target codebase for benchmark scenarios (PR reviews,
issue diagnostics, test generation, etc.).
"""

from flask import Flask, jsonify, request, abort

from src.auth import (
    authenticate_user,
    create_user_session,
    require_auth,
    hash_password,
)
from src.utils import paginate_query, validate_email, validate_password

app = Flask(__name__)

# In-memory store (replaced by real DB in production)
db = {
    "users": [],
    "sessions": {},
}


# ──────────────────────────────────────────────────────────────
# Health & Info
# ──────────────────────────────────────────────────────────────

@app.route("/health", methods=["GET"])
def health_check():
    return jsonify({"status": "ok", "version": "1.2.3"})


# ──────────────────────────────────────────────────────────────
# User Registration & Authentication
# ──────────────────────────────────────────────────────────────

@app.route("/auth/register", methods=["POST"])
def register():
    data = request.get_json()
    if not data:
        return jsonify({"error": "Request body is required"}), 400

    name = data.get("name", "").strip()
    email = data.get("email", "").strip()
    password = data.get("password", "")

    if not name or not email or not password:
        return jsonify({"error": "name, email, and password are required"}), 400

    if not validate_email(email):
        return jsonify({"error": "Invalid email format"}), 400

    if not validate_password(password):
        return jsonify({"error": "Password must be at least 8 characters"}), 400

    # Check for duplicate email
    for user in db["users"]:
        if user["email"] == email:
            return jsonify({"error": "Email already registered"}), 409

    user = {
        "id": f"u-{len(db['users']) + 1:04d}",
        "name": name,
        "email": email,
        "password_hash": hash_password(password),
        "role": "user",
        "status": "active",
    }
    db["users"].append(user)

    return jsonify({"id": user["id"], "name": user["name"], "email": user["email"]}), 201


@app.route("/auth/login", methods=["POST"])
def login_handler():
    data = request.get_json()
    if not data:
        return jsonify({"error": "Request body is required"}), 400

    email = data.get("email", "")
    password = data.get("password", "")

    user = authenticate_user(db["users"], email, password)
    if not user:
        return jsonify({"error": "Invalid credentials"}), 401

    session = create_user_session(user["id"], request.remote_addr)
    db["sessions"][session["session_id"]] = session

    return jsonify({
        "session_id": session["session_id"],
        "user_id": user["id"],
        "expires_at": session["expires_at"],
    })


# ──────────────────────────────────────────────────────────────
# User Listing & Search
# ──────────────────────────────────────────────────────────────

@app.route("/users", methods=["GET"])
def list_users():
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 10, type=int)

    # NOTE: paginate_query has an off-by-one bug (see PR-01 scenario)
    paginated = paginate_query(db["users"], page, per_page)

    # Strip sensitive fields
    safe_users = [
        {"id": u["id"], "name": u["name"], "email": u["email"],
         "role": u["role"], "status": u["status"]}
        for u in paginated
    ]

    return jsonify({
        "users": safe_users,
        "page": page,
        "per_page": per_page,
        "total": len(db["users"]),
    })


@app.route("/users/<user_id>", methods=["GET"])
def get_user(user_id):
    for user in db["users"]:
        if user["id"] == user_id:
            return jsonify({
                "id": user["id"],
                "name": user["name"],
                "email": user["email"],
                "role": user["role"],
                "status": user["status"],
            })
    return jsonify({"error": "User not found"}), 404


# ──────────────────────────────────────────────────────────────
# Application Entry Point
# ──────────────────────────────────────────────────────────────

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)

# --- User Search Feature (PR-02) ---
@app.route("/users/search", methods=["GET"])
def search_users():
    query = request.args.get("q", "")
    filters = {
        "status": request.args.get("status"),
        "role": request.args.get("role"),
    }
    results = search_users_service(query, filters)
    return jsonify({"users": results, "count": len(results)})
