# Benchmarking Plan: ChatGPT-OSS-120B vs Auto LLM

## 1. Objective

Compare the performance, quality, and cost-effectiveness of the h2oGPTe GitHub Actions agent when configured with:

| Configuration | `llm` Input Value | Description |
|---|---|---|
| **ChatGPT-OSS-120B** | `"chatgpt-oss-120b"` | Fixed model — open-source 120B-parameter GPT variant |
| **Auto LLM** | `"auto"` (default) | h2oGPTe selects the best available state-of-the-art model at runtime |

The benchmark will measure **response quality**, **latency**, **cost**, **tool-use effectiveness**, and **reliability** across a standardized set of real-world GitHub scenarios.

---

## 2. Scope

### In Scope
- PR code review (single-file and multi-file diffs)
- Issue triage and context analysis
- Test generation from PR diffs
- Documentation generation
- Slash command execution (`/review`, `/explain`, `/test`, etc.)
- Agent tool usage via GitHub MCP (read files, list issues, create comments)

### Out of Scope
- Load/stress testing of the h2oGPTe backend
- Benchmarking the GitHub MCP server itself
- Network latency variations across regions
- Guardrails/PII filtering performance (orthogonal to LLM choice)

---

## 3. Test Scenarios

Each scenario is a reproducible GitHub event that triggers the agent. Scenarios are grouped by difficulty and event type.

### 3.1 PR Code Review

| ID | Scenario | Complexity | Description |
|---|---|---|---|
| PR-01 | Single-file bug fix | Low | Small Python fix (< 30 lines changed), obvious bug |
| PR-02 | Multi-file feature addition | Medium | New feature across 3-5 files with tests |
| PR-03 | Large refactor | High | 10+ files changed, architectural restructuring |
| PR-04 | Security-sensitive change | High | Auth/crypto code changes requiring security review |
| PR-05 | Cross-language PR | Medium | Changes spanning TypeScript + Python + YAML |

### 3.2 Issue Assistance

| ID | Scenario | Complexity | Description |
|---|---|---|---|
| ISS-01 | Bug report triage | Low | Clear bug report with reproduction steps |
| ISS-02 | Feature request analysis | Medium | Ambiguous feature request needing codebase exploration |
| ISS-03 | Error diagnosis | High | Stack trace + logs, agent must investigate root cause |

### 3.3 Automated Workflows

| ID | Scenario | Complexity | Description |
|---|---|---|---|
| AUTO-01 | Auto PR review | Medium | Automatic review triggered on PR open (no explicit instruction) |
| AUTO-02 | Auto test generation | High | Generate unit tests for new code in a PR |
| AUTO-03 | Auto documentation | Medium | Generate/update docs based on code changes |

### 3.4 Tool-Heavy Scenarios

| ID | Scenario | Complexity | Description |
|---|---|---|---|
| TOOL-01 | Cross-reference issues | Medium | Agent must list and read related issues to answer |
| TOOL-02 | Multi-step PR creation | High | Agent must read files, reason, and create a follow-up PR |
| TOOL-03 | Repository exploration | Medium | Agent must navigate repo structure to answer a question |

**Total: 13 scenarios** covering the full range of agent capabilities.

---

## 4. Metrics

### 4.1 Primary Metrics (Captured from `UsageStats`)

These are already emitted by the h2oGPTe backend per invocation.

| Metric | Source | Unit | Description |
|---|---|---|---|
| `response_time` | `UsageStats` | ms | Total LLM inference time |
| `queue_time` | `UsageStats` | ms | Time spent waiting in h2oGPTe queue |
| `retrieval_time` | `UsageStats` | ms | RAG retrieval time (if applicable) |
| `cost` | `UsageStats` | USD | API cost for the request |
| `llm` | `UsageStats` | string | Actual model name used (important for `auto`) |

### 4.2 Derived Metrics

| Metric | Calculation | Unit |
|---|---|---|
| **Total Wall Time** | GitHub Action job duration (start to finish) | seconds |
| **Agent Turns Used** | Count of reasoning turns from chat messages | integer |
| **Tool Calls Made** | Count of MCP tool invocations in session | integer |
| **Token Usage** | Input + output tokens (if available from session) | tokens |
| **Cost per Turn** | `cost / agent_turns` | USD |

### 4.3 Quality Metrics (Human Evaluation)

Each response is scored by **2 independent reviewers** on a 1-5 Likert scale:

| Dimension | Description | 1 (Poor) | 5 (Excellent) |
|---|---|---|---|
| **Correctness** | Are the facts, code suggestions, and analysis accurate? | Major errors, hallucinations | Fully accurate, no mistakes |
| **Completeness** | Does the response address all aspects of the request? | Misses key points | Comprehensive coverage |
| **Actionability** | Can the developer act on the feedback immediately? | Vague, unhelpful | Specific, actionable steps |
| **Code Quality** | Is generated/suggested code well-structured and idiomatic? | Broken or anti-pattern | Production-ready |
| **Relevance** | Does the response stay focused on the actual request? | Off-topic, rambling | Precisely on-target |
| **Tool Usage** | Did the agent use tools appropriately and efficiently? | Unnecessary/missing tool calls | Optimal tool selection |

**Inter-rater reliability**: Compute Cohen's kappa; re-calibrate if kappa < 0.6.

### 4.4 Failure Metrics

| Metric | Description |
|---|---|
| **Error Rate** | Percentage of runs that fail (non-zero exit, no response posted) |
| **Timeout Rate** | Percentage of runs that hit `agent_total_timeout` |
| **Empty Response Rate** | Percentage of runs that produce an empty or placeholder response |
| **Hallucination Rate** | Percentage of responses containing verifiably false statements |

---

## 5. Test Environment

### 5.1 Infrastructure

| Component | Configuration |
|---|---|
| **GitHub** | Dedicated benchmark repository (private) with controlled PRs/issues |
| **h2oGPTe Instance** | Production endpoint (`https://h2ogpte.genai.h2o.ai`) |
| **Runner** | GitHub-hosted `ubuntu-latest` runner (consistent environment) |
| **Bun Version** | 1.2.15 (pinned in `action.yml`) |

### 5.2 Agent Configuration (Fixed Across Both LLMs)

Both configurations share identical settings except for `llm`:

```yaml
# Shared settings
agent_max_turns: "auto"
agent_accuracy: "standard"
agent_total_timeout: 3600
github_mcp_allowed_toolsets: "context,repos,issues,pull_requests,users"
# No guardrails (to isolate LLM performance)
# No collection_id (fresh collection each run)
# No custom prompt (default behavior)
```

### 5.3 Controlled Variables

| Variable | How Controlled |
|---|---|
| Input data | Identical PRs/issues used for both configs |
| Network | Same runner region, sequential runs to avoid contention |
| Tool availability | Same MCP tools and toolsets enabled |
| Agent config | Identical `agent_accuracy`, `agent_max_turns`, `agent_total_timeout` |
| h2oGPTe version | Runs executed within same maintenance window |

---

## 6. Execution Plan

### 6.1 Benchmark Workflow

Create a dedicated GitHub Actions workflow (`benchmark.yml`) that:

1. Accepts `llm` as a workflow input
2. Runs each scenario against the configured LLM
3. Collects all metrics into a structured JSON artifact
4. Uploads results as workflow artifacts

```yaml
# .github/workflows/benchmark.yml
name: LLM Benchmark
on:
  workflow_dispatch:
    inputs:
      llm:
        description: "LLM to benchmark"
        required: true
        type: choice
        options:
          - "auto"
          - "chatgpt-oss-120b"
      run_id:
        description: "Benchmark run identifier"
        required: true
        type: string

jobs:
  benchmark:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        scenario: [PR-01, PR-02, PR-03, PR-04, PR-05, ISS-01, ISS-02, ISS-03, AUTO-01, AUTO-02, AUTO-03, TOOL-01, TOOL-02, TOOL-03]
    steps:
      - uses: actions/checkout@v4
      - name: Run scenario ${{ matrix.scenario }}
        uses: ./
        with:
          llm: ${{ inputs.llm }}
          github_token: ${{ secrets.GITHUB_TOKEN }}
          h2ogpte_api_key: ${{ secrets.H2OGPTE_API_KEY }}
          agent_accuracy: "standard"
          agent_max_turns: "auto"
          agent_total_timeout: 3600
      - name: Collect metrics
        run: |
          # Extract UsageStats from job summary and scenario response
          # Save as JSON artifact
      - uses: actions/upload-artifact@v4
        with:
          name: benchmark-${{ inputs.llm }}-${{ matrix.scenario }}
          path: results/
```

### 6.2 Execution Schedule

| Phase | Duration | Activity |
|---|---|---|
| **Phase 0: Setup** | 1 week | Create benchmark repo, seed PRs/issues, build workflow |
| **Phase 1: Dry Run** | 2 days | Run 2-3 scenarios per LLM to validate pipeline |
| **Phase 2: Full Run** | 1 week | 3 complete runs per LLM (13 scenarios x 2 LLMs x 3 runs = 78 runs) |
| **Phase 3: Evaluation** | 1 week | Human scoring, statistical analysis, report generation |

### 6.3 Repetition Strategy

- **3 runs per scenario per LLM** to account for non-determinism
- Runs are interleaved (not batched by LLM) to control for temporal effects:
  ```
  Run 1: auto/PR-01 → oss-120b/PR-01 → auto/PR-02 → oss-120b/PR-02 → ...
  Run 2: (same order)
  Run 3: (same order)
  ```

---

## 7. Benchmark Repository Setup

### 7.1 Repository Structure

```
h2ogpte-benchmark/
├── .github/
│   └── workflows/
│       └── benchmark.yml
├── scenarios/
│   ├── PR-01/                    # Each scenario has its own branch + fixtures
│   │   ├── description.md        # What the scenario tests
│   │   ├── expected_behavior.md  # Gold-standard expected output
│   │   └── branch: scenario/pr-01
│   ├── PR-02/
│   │   └── ...
│   ├── ISS-01/
│   │   ├── description.md
│   │   ├── issue_body.md         # Issue content to create
│   │   └── expected_behavior.md
│   └── ...
├── results/                      # Collected benchmark data
│   ├── raw/                      # Raw JSON per run
│   └── aggregated/               # Processed summaries
├── scripts/
│   ├── setup-scenarios.sh        # Create PRs/issues for benchmark
│   ├── collect-metrics.sh        # Extract metrics from job summaries
│   └── analyze-results.py        # Statistical analysis + charts
└── src/                          # Sample application code for scenarios
    ├── app.py
    ├── auth.py
    ├── utils.py
    └── tests/
```

### 7.2 Scenario Seeding

For each PR scenario, create a branch with predetermined changes:

```bash
# Example: PR-01 (single-file bug fix)
git checkout -b scenario/pr-01
# Introduce a known off-by-one error in src/utils.py
# Create PR with title "Fix pagination offset calculation"
# PR body: "@h2ogpte Review this fix for the pagination bug reported in #42"
```

For issue scenarios, create issues with predetermined bodies:

```bash
# Example: ISS-01 (bug report)
gh issue create \
  --title "Pagination returns duplicate results on page 2" \
  --body "$(cat scenarios/ISS-01/issue_body.md)" \
  --label "bug"
# Then comment: "@h2ogpte Can you help diagnose this?"
```

---

## 8. Data Collection

### 8.1 Per-Run Data Payload

Each benchmark run produces a JSON record:

```json
{
  "run_id": "bench-2026-02-16-001",
  "scenario_id": "PR-01",
  "llm_config": "chatgpt-oss-120b",
  "llm_actual": "chatgpt-oss-120b",
  "timestamp": "2026-02-16T10:30:00Z",
  "metrics": {
    "response_time_ms": 12450,
    "queue_time_ms": 320,
    "retrieval_time_ms": 0,
    "wall_time_s": 45,
    "cost_usd": 0.0234,
    "agent_turns": 5,
    "tool_calls": 3,
    "input_tokens": 8500,
    "output_tokens": 1200
  },
  "quality": {
    "correctness": null,
    "completeness": null,
    "actionability": null,
    "code_quality": null,
    "relevance": null,
    "tool_usage": null
  },
  "outcome": {
    "success": true,
    "error": null,
    "timed_out": false,
    "response_length_chars": 2340,
    "response_posted": true
  },
  "response_text": "...",
  "github_comment_url": "https://github.com/..."
}
```

### 8.2 Collection Method

1. **Automated metrics**: Extracted from h2oGPTe `UsageStats` via the action's existing summary statistics pipeline
2. **Wall time**: Captured from GitHub Actions job timing
3. **Response text**: Captured from the GitHub comment posted by the agent
4. **Quality scores**: Filled in during Phase 3 by human reviewers via a scoring spreadsheet

---

## 9. Analysis Plan

### 9.1 Statistical Methods

| Analysis | Method | Purpose |
|---|---|---|
| Central tendency | Median + IQR (non-normal distributions expected) | Summarize typical performance |
| LLM comparison | Mann-Whitney U test (per metric, per scenario) | Test for significant differences |
| Overall comparison | Wilcoxon signed-rank test (paired by scenario) | Paired comparison across all scenarios |
| Effect size | Cliff's delta | Quantify magnitude of differences |
| Quality comparison | Weighted average quality score | Aggregate human ratings |
| Cost-quality tradeoff | Pareto analysis | Identify cost-efficiency frontier |

### 9.2 Visualizations

1. **Box plots**: Response time, cost, and turns distributions per LLM
2. **Radar chart**: Average quality scores (6 dimensions) per LLM
3. **Scatter plot**: Cost vs. quality score per scenario, colored by LLM
4. **Bar chart**: Success/failure/timeout rates per LLM
5. **Heatmap**: Scenario x Metric matrix showing which LLM wins each cell
6. **Pareto front**: Cost-efficiency curve (cost vs. composite quality)

### 9.3 Key Comparisons

| Question | Metrics Used | Decision Criteria |
|---|---|---|
| Which is faster? | `response_time`, `wall_time` | Lower median with p < 0.05 |
| Which is cheaper? | `cost`, `cost_per_turn` | Lower median with p < 0.05 |
| Which produces better reviews? | Quality scores (PR scenarios) | Higher mean quality with kappa > 0.6 |
| Which uses tools better? | `tool_usage` quality score, `tool_calls` count | Fewer unnecessary calls, no missing calls |
| Which is more reliable? | Error rate, timeout rate, empty response rate | Lower failure rates |
| Which is more cost-effective? | Composite quality / cost ratio | Higher ratio |

---

## 10. Reporting

### 10.1 Final Report Structure

```
1. Executive Summary
   - Winner per category (speed, cost, quality, reliability)
   - Overall recommendation

2. Methodology
   - Scenarios, metrics, and execution details

3. Results
   3.1 Performance (latency, throughput)
   3.2 Cost Analysis
   3.3 Quality Assessment
   3.4 Reliability
   3.5 Tool Usage Patterns

4. Statistical Analysis
   - Significance tests and effect sizes

5. Scenario-Level Breakdown
   - Per-scenario comparison tables and notes

6. Recommendations
   - When to use each LLM
   - Suggested default configuration

7. Appendix
   - Raw data tables
   - Reviewer calibration notes
   - Scenario descriptions and expected outputs
```

### 10.2 Deliverables

| Deliverable | Format | Audience |
|---|---|---|
| Benchmark report | Markdown / PDF | Engineering team |
| Raw results | JSON + CSV | Data analysis |
| Dashboard | GitHub Pages or Jupyter notebook | Stakeholders |
| Recommendation memo | 1-page summary | Decision-makers |

---

## 11. Risks and Mitigations

| Risk | Impact | Mitigation |
|---|---|---|
| h2oGPTe backend instability during benchmark | Invalid timing data | Run during low-traffic windows; retry failed runs |
| `auto` selects different models across runs | Inconsistent comparison | Log actual model used; group results by actual model |
| Rate limiting on h2oGPTe API | Incomplete benchmark | Space runs with delays; coordinate with h2oGPTe team |
| Reviewer bias in quality scoring | Skewed quality results | Blind evaluation (reviewers don't know which LLM); 2 reviewers + kappa |
| Scenario data leakage (model trained on benchmark data) | Inflated quality scores | Use novel, custom scenarios not in public training data |
| ChatGPT-OSS-120B unavailable in h2oGPTe | Cannot benchmark | Verify model availability before Phase 2; have fallback model |

---

## 12. Success Criteria

The benchmark is considered complete and actionable when:

- [ ] All 13 scenarios executed successfully for both LLMs (3 runs each, 78 total)
- [ ] All automated metrics collected with < 5% missing data
- [ ] Human quality scores completed for all runs (Cohen's kappa >= 0.6)
- [ ] Statistical analysis completed with significance tests
- [ ] Final report delivered with clear recommendation
- [ ] Decision made on default `llm` value for the action

---

## 13. Timeline

```
Week 1  ████████  Phase 0: Setup (repo, scenarios, workflow)
Week 2  ██░░░░░░  Phase 1: Dry run + pipeline validation
Week 2  ░░████░░  Phase 2: Full benchmark execution (78 runs)
Week 3  ████████  Phase 3: Human evaluation + analysis
Week 4  ████░░░░  Report writing + review
Week 4  ░░░░██░░  Present findings + decide default config
```
