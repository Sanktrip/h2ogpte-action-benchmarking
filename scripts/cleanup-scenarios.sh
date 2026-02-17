#!/usr/bin/env bash
# cleanup-scenarios.sh
# Deletes all branches, PRs, issues, and issue comments created by setup-scenarios.sh.
# Prerequisites: gh CLI authenticated, git configured, repository cloned.
#
# Usage: ./scripts/cleanup-scenarios.sh [--dry-run]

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

# Scenario branches created by setup-scenarios.sh
PR_BRANCHES=(
  "scenario/pr-01"
  "scenario/pr-02"
  "scenario/pr-03"
  "scenario/pr-04"
  "scenario/pr-05"
)

# PR titles created by setup-scenarios.sh (used to find PRs)
PR_TITLES=(
  "Fix pagination offset calculation"
  "Add user search and filter feature"
  "Refactor to service-layer architecture"
  "Update authentication security parameters"
  "Add notification feature (frontend + backend + CI)"
)

# Issue titles created by setup-scenarios.sh (used to find issues)
ISSUE_TITLES=(
  "Pagination returns duplicate results on page 2"
  "Improve search functionality"
  "Intermittent 500 errors during login under load"
)

# ──────────────────────────────────────────────────────────────
# Close and delete PRs
# ──────────────────────────────────────────────────────────────

cleanup_prs() {
  log "Cleaning up PRs..."

  for title in "${PR_TITLES[@]}"; do
    log "  Looking for PR: $title"

    # Find PRs matching the title (open or closed)
    pr_numbers=$(gh pr list --state all --search "$title" --json number,title \
      --jq ".[] | select(.title == \"$title\") | .number" 2>/dev/null || true)

    if [ -z "$pr_numbers" ]; then
      log "  No PR found with title: $title"
      continue
    fi

    for pr_num in $pr_numbers; do
      log "  Closing and deleting PR #$pr_num: $title"

      # Close the PR if it's open
      run_cmd "gh pr close '$pr_num' --delete-branch 2>/dev/null || true"

      # Delete all review comments on the PR
      comment_ids=$(gh api "repos/{owner}/{repo}/pulls/$pr_num/comments" \
        --jq '.[].id' 2>/dev/null || true)
      for cid in $comment_ids; do
        log "    Deleting PR review comment $cid"
        run_cmd "gh api -X DELETE 'repos/{owner}/{repo}/pulls/comments/$cid' 2>/dev/null || true"
      done

      # Delete all issue-style comments on the PR
      issue_comment_ids=$(gh api "repos/{owner}/{repo}/issues/$pr_num/comments" \
        --jq '.[].id' 2>/dev/null || true)
      for cid in $issue_comment_ids; do
        log "    Deleting PR issue comment $cid"
        run_cmd "gh api -X DELETE 'repos/{owner}/{repo}/issues/comments/$cid' 2>/dev/null || true"
      done
    done
  done
}

# ──────────────────────────────────────────────────────────────
# Close and delete issues
# ──────────────────────────────────────────────────────────────

cleanup_issues() {
  log "Cleaning up issues..."

  for title in "${ISSUE_TITLES[@]}"; do
    log "  Looking for issue: $title"

    # Find issues matching the title (open or closed, excluding PRs)
    issue_numbers=$(gh issue list --state all --search "$title" --json number,title \
      --jq ".[] | select(.title == \"$title\") | .number" 2>/dev/null || true)

    if [ -z "$issue_numbers" ]; then
      log "  No issue found with title: $title"
      continue
    fi

    for issue_num in $issue_numbers; do
      log "  Processing issue #$issue_num: $title"

      # Delete all comments on the issue
      comment_ids=$(gh api "repos/{owner}/{repo}/issues/$issue_num/comments" \
        --jq '.[].id' 2>/dev/null || true)
      for cid in $comment_ids; do
        log "    Deleting issue comment $cid"
        run_cmd "gh api -X DELETE 'repos/{owner}/{repo}/issues/comments/$cid' 2>/dev/null || true"
      done

      # Close the issue
      log "  Closing issue #$issue_num"
      run_cmd "gh issue close '$issue_num' 2>/dev/null || true"

      # Delete the issue (requires admin permissions)
      log "  Deleting issue #$issue_num"
      run_cmd "gh api -X DELETE 'repos/{owner}/{repo}/issues/$issue_num' 2>/dev/null || true"
    done
  done
}

# ──────────────────────────────────────────────────────────────
# Delete remote and local branches
# ──────────────────────────────────────────────────────────────

cleanup_branches() {
  log "Cleaning up branches..."

  # Ensure we're on main before deleting branches
  run_cmd "git checkout main 2>/dev/null || true"

  for branch in "${PR_BRANCHES[@]}"; do
    # Delete remote branch via GitHub API (more reliable than git push --delete)
    log "  Deleting remote branch: $branch"
    run_cmd "gh api -X DELETE 'repos/{owner}/{repo}/git/refs/heads/$branch' 2>/dev/null || true"

    # Delete local branch
    if git rev-parse --verify "$branch" &>/dev/null; then
      log "  Deleting local branch: $branch"
      run_cmd "git branch -D '$branch' 2>/dev/null || true"
    else
      log "  Local branch not found: $branch"
    fi
  done

  # Prune stale remote tracking refs
  run_cmd "git fetch origin --prune 2>/dev/null || true"
}

# ──────────────────────────────────────────────────────────────
# Main execution
# ──────────────────────────────────────────────────────────────

log "Starting benchmark scenario cleanup"
log "Repository: $REPO_ROOT"
[ "$DRY_RUN" = "--dry-run" ] && log "DRY RUN MODE — no changes will be made"

cleanup_prs
cleanup_issues
cleanup_branches

log ""
log "Cleanup complete."
log "Verify with:"
log "  gh pr list --state all"
log "  gh issue list --state all"
log "  git branch -a"
