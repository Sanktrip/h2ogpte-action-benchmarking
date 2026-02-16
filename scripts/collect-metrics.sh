#!/usr/bin/env bash
# collect-metrics.sh
# Extracts benchmark metrics from GitHub Actions job summaries and artifacts.
#
# Usage: ./scripts/collect-metrics.sh --run-id <run_id> [--llm <llm>] [--output-dir <dir>]

set -euo pipefail

REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OUTPUT_DIR="$REPO_ROOT/results/raw"
RUN_ID=""
LLM=""

# ──────────────────────────────────────────────────────────────
# Argument parsing
# ──────────────────────────────────────────────────────────────

while [[ $# -gt 0 ]]; do
  case "$1" in
    --run-id)  RUN_ID="$2"; shift 2 ;;
    --llm)     LLM="$2"; shift 2 ;;
    --output-dir) OUTPUT_DIR="$2"; shift 2 ;;
    *) echo "Unknown option: $1"; exit 1 ;;
  esac
done

if [ -z "$RUN_ID" ]; then
  echo "Error: --run-id is required"
  echo "Usage: $0 --run-id <run_id> [--llm <llm>] [--output-dir <dir>]"
  exit 1
fi

log() { echo "[$(date -u +%H:%M:%S)] $*"; }

mkdir -p "$OUTPUT_DIR"

# ──────────────────────────────────────────────────────────────
# Download artifacts from the benchmark workflow run
# ──────────────────────────────────────────────────────────────

log "Collecting metrics for run: $RUN_ID"

# Find the workflow run by name/ID
WORKFLOW_RUNS=$(gh run list \
  --workflow=benchmark.yml \
  --json databaseId,displayTitle,status,conclusion \
  --limit 20)

log "Recent benchmark runs:"
echo "$WORKFLOW_RUNS" | jq -r '.[] | "  \(.databaseId) | \(.displayTitle) | \(.status) | \(.conclusion)"'

# Download artifacts matching the run_id pattern
ARTIFACTS_DIR="$OUTPUT_DIR/artifacts-$RUN_ID"
mkdir -p "$ARTIFACTS_DIR"

log "Downloading artifacts matching pattern: benchmark-*-$RUN_ID"

ARTIFACT_LIST=$(gh api repos/:owner/:repo/actions/artifacts \
  --paginate \
  --jq ".artifacts[] | select(.name | contains(\"$RUN_ID\")) | .name" 2>/dev/null || true)

if [ -z "$ARTIFACT_LIST" ]; then
  log "WARNING: No artifacts found for run $RUN_ID"
  log "Trying to download from most recent workflow run..."

  # Fallback: download from the most recent run
  LATEST_RUN_ID=$(echo "$WORKFLOW_RUNS" | jq -r '.[0].databaseId')
  if [ -n "$LATEST_RUN_ID" ] && [ "$LATEST_RUN_ID" != "null" ]; then
    gh run download "$LATEST_RUN_ID" --dir "$ARTIFACTS_DIR" 2>/dev/null || true
  fi
else
  for ARTIFACT_NAME in $ARTIFACT_LIST; do
    log "Downloading: $ARTIFACT_NAME"
    gh run download --name "$ARTIFACT_NAME" --dir "$ARTIFACTS_DIR/$ARTIFACT_NAME" 2>/dev/null || true
  done
fi

# ──────────────────────────────────────────────────────────────
# Merge individual scenario results into a single file
# ──────────────────────────────────────────────────────────────

MERGED_FILE="$OUTPUT_DIR/$RUN_ID.json"

log "Merging results into: $MERGED_FILE"

# Find all individual JSON result files
JSON_FILES=$(find "$ARTIFACTS_DIR" -name "*.json" -type f 2>/dev/null || true)

if [ -z "$JSON_FILES" ]; then
  log "No JSON result files found in artifacts"
  exit 0
fi

# Merge into a JSON array
echo "[" > "$MERGED_FILE"
FIRST=true
for f in $JSON_FILES; do
  if [ "$FIRST" = true ]; then
    FIRST=false
  else
    echo "," >> "$MERGED_FILE"
  fi
  cat "$f" >> "$MERGED_FILE"
done
echo "]" >> "$MERGED_FILE"

# Validate JSON
if python3 -c "import json; json.load(open('$MERGED_FILE'))" 2>/dev/null; then
  log "Valid JSON generated: $MERGED_FILE"
else
  log "WARNING: Generated JSON may be malformed"
fi

# ──────────────────────────────────────────────────────────────
# Summary statistics
# ──────────────────────────────────────────────────────────────

SCENARIO_COUNT=$(echo "$JSON_FILES" | wc -l | tr -d ' ')
log "Collected results for $SCENARIO_COUNT scenarios"

if command -v python3 &>/dev/null; then
  python3 -c "
import json
with open('$MERGED_FILE') as f:
    data = json.load(f)
print(f'Total scenarios: {len(data)}')
successes = sum(1 for d in data if d.get('outcome', {}).get('success'))
failures = len(data) - successes
print(f'Successes: {successes}')
print(f'Failures: {failures}')
wall_times = [d['metrics']['wall_time_s'] for d in data if d.get('metrics', {}).get('wall_time_s')]
if wall_times:
    print(f'Wall time — min: {min(wall_times)}s, max: {max(wall_times)}s, avg: {sum(wall_times)/len(wall_times):.1f}s')
"
fi

log "Collection complete. Results saved to: $MERGED_FILE"
log "Run analysis with: python3 scripts/analyze-results.py --input-dir $OUTPUT_DIR --run-id $RUN_ID"
