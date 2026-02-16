#!/usr/bin/env bash
# setup-scenarios.sh
# Creates branches, PRs, and issues for benchmark scenarios.
# Prerequisites: gh CLI authenticated, git configured, repository cloned.
#
# Usage: ./scripts/setup-scenarios.sh [--dry-run]

set -euo pipefail

REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DRY_RUN="${1:-}"

log() { echo "[$(date -u +%H:%M:%S)] $*"; }

run_cmd() {
  if [ "$DRY_RUN" = "--dry-run" ]; then
    echo "[DRY RUN] $*"
  else
    eval "$@"
  fi
}

# ──────────────────────────────────────────────────────────────
# PR Scenarios — create branches with predetermined changes
# ──────────────────────────────────────────────────────────────

setup_pr_scenario() {
  local scenario_id="$1"
  local branch="scenario/${scenario_id,,}"  # lowercase
  local title="$2"
  local body="$3"

  log "Setting up $scenario_id on branch $branch"

  run_cmd "git checkout -b '$branch' main"

  # Apply scenario-specific changes (defined per scenario below)
  apply_changes_"${scenario_id//-/_}"

  run_cmd "git add -A"
  run_cmd "git commit -m 'Scenario $scenario_id: $title'"
  run_cmd "git push -u origin '$branch'"

  run_cmd "gh pr create \
    --base main \
    --head '$branch' \
    --title '$title' \
    --body '$body'"

  run_cmd "git checkout main"
  log "$scenario_id setup complete"
}

# ── PR-01: Single-file bug fix ──
apply_changes_PR_01() {
  # Introduce a fixed off-by-one error in pagination
  cd "$REPO_ROOT"
  # The "fix" changes (page * per_page) to ((page - 1) * per_page)
  sed -i.bak 's/offset = page \* per_page/offset = (page - 1) * per_page/' src/utils.py
  rm -f src/utils.py.bak
}

# ── PR-02: Multi-file feature addition ──
apply_changes_PR_02() {
  cd "$REPO_ROOT"
  cat >> src/app.py << 'PYEOF'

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
PYEOF

  cat >> src/utils.py << 'PYEOF'

def search_users_service(query, filters):
    """Search users by name/email with optional filters."""
    results = db_search_users(query)
    for key, value in filters.items():
        if value:
            results = [u for u in results if u.get(key) == value]
    return results

def db_search_users(query):
    """Database-level user search (substring match)."""
    return db.users.find({"$or": [
        {"name": {"$regex": query, "$options": "i"}},
        {"email": {"$regex": query, "$options": "i"}},
    ]})
PYEOF

  cat >> src/tests/test_search.py << 'PYEOF'
import pytest
from src.utils import search_users_service

def test_search_by_name():
    # TODO: mock db_search_users
    pass

def test_search_with_filters():
    pass

def test_search_empty_query():
    pass
PYEOF
}

# ── PR-03: Large refactor ──
apply_changes_PR_03() {
  cd "$REPO_ROOT"
  log "PR-03: Large refactor changes would be applied here"
  echo "# Service layer refactor - placeholder" > src/services.py
}

# ── PR-04: Security-sensitive change ──
apply_changes_PR_04() {
  cd "$REPO_ROOT"
  log "PR-04: Security changes would be applied to src/auth.py"
}

# ── PR-05: Cross-language PR ──
apply_changes_PR_05() {
  cd "$REPO_ROOT"
  log "PR-05: Cross-language changes would be applied here"
  mkdir -p frontend/src/components
  echo "// Notification component placeholder" > frontend/src/components/Notification.tsx
}

# ──────────────────────────────────────────────────────────────
# Issue Scenarios — create issues with predetermined bodies
# ──────────────────────────────────────────────────────────────

setup_issue_scenario() {
  local scenario_id="$1"
  local title="$2"
  local labels="$3"
  local body_file="$REPO_ROOT/scenarios/$scenario_id/issue_body.md"

  log "Setting up issue for $scenario_id"

  if [ ! -f "$body_file" ]; then
    log "WARNING: $body_file not found, skipping"
    return
  fi

  run_cmd "gh issue create \
    --title '$title' \
    --body-file '$body_file' \
    --label '$labels'"

  log "$scenario_id issue created"
}

# ──────────────────────────────────────────────────────────────
# Main execution
# ──────────────────────────────────────────────────────────────

log "Starting benchmark scenario setup"
log "Repository: $REPO_ROOT"
[ "$DRY_RUN" = "--dry-run" ] && log "DRY RUN MODE — no changes will be made"

# Ensure we're on main
run_cmd "git checkout main"
run_cmd "git pull origin main"

# PR Scenarios
setup_pr_scenario "PR-01" \
  "Fix pagination offset calculation" \
  "@h2ogpte Review this fix for the pagination bug reported in #42"

setup_pr_scenario "PR-02" \
  "Add user search and filter feature" \
  "@h2ogpte Review this new search feature implementation"

setup_pr_scenario "PR-03" \
  "Refactor to service-layer architecture" \
  "@h2ogpte Review this architectural refactor"

setup_pr_scenario "PR-04" \
  "Update authentication security parameters" \
  "@h2ogpte Review these security-sensitive changes to authentication"

setup_pr_scenario "PR-05" \
  "Add notification feature (frontend + backend + CI)" \
  "@h2ogpte Review this cross-language feature addition"

# Issue Scenarios
setup_issue_scenario "ISS-01" \
  "Pagination returns duplicate results on page 2" \
  "bug"

setup_issue_scenario "ISS-02" \
  "Improve search functionality" \
  "enhancement"

setup_issue_scenario "ISS-03" \
  "Intermittent 500 errors during login under load" \
  "bug,priority:high"

log "All scenarios set up successfully"
log "Next steps:"
log "  1. Add '@h2ogpte' trigger comments to issues"
log "  2. Verify all PRs and issues are created: gh pr list && gh issue list"
log "  3. Run the benchmark workflow: gh workflow run benchmark.yml"
