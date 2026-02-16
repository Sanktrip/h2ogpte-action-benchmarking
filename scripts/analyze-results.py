#!/usr/bin/env python3
"""
analyze-results.py

Statistical analysis and visualization of benchmark results.
Compares ChatGPT-OSS-120B vs Auto LLM across all scenarios.

Usage:
    python3 scripts/analyze-results.py \
        --input-dir results/raw/ \
        --output-dir results/aggregated/ \
        --run-id bench-2026-02-16-001 \
        --llm auto
"""

import argparse
import json
import os
import sys
from collections import defaultdict
from pathlib import Path

# Optional imports for statistical analysis
try:
    import numpy as np
    HAS_NUMPY = True
except ImportError:
    HAS_NUMPY = False

try:
    from scipy import stats as scipy_stats
    HAS_SCIPY = True
except ImportError:
    HAS_SCIPY = False


def load_results(input_dir: str) -> list[dict]:
    """Load all benchmark result JSON files from the input directory."""
    results = []
    input_path = Path(input_dir)

    for json_file in input_path.rglob("*.json"):
        try:
            with open(json_file) as f:
                data = json.load(f)
                if isinstance(data, list):
                    results.extend(data)
                elif isinstance(data, dict):
                    results.append(data)
        except (json.JSONDecodeError, OSError) as e:
            print(f"Warning: Could not load {json_file}: {e}", file=sys.stderr)

    return results


def group_by_llm(results: list[dict]) -> dict[str, list[dict]]:
    """Group results by LLM configuration."""
    groups = defaultdict(list)
    for r in results:
        llm = r.get("llm_config", "unknown")
        groups[llm].append(r)
    return dict(groups)


def group_by_scenario(results: list[dict]) -> dict[str, list[dict]]:
    """Group results by scenario ID."""
    groups = defaultdict(list)
    for r in results:
        scenario = r.get("scenario_id", "unknown")
        groups[scenario].append(r)
    return dict(groups)


def compute_summary_stats(values: list[float]) -> dict:
    """Compute summary statistics for a list of values."""
    if not values:
        return {"count": 0, "mean": None, "median": None, "std": None,
                "min": None, "max": None, "q1": None, "q3": None}

    sorted_vals = sorted(values)
    n = len(sorted_vals)
    mean = sum(sorted_vals) / n
    median = sorted_vals[n // 2] if n % 2 else (sorted_vals[n // 2 - 1] + sorted_vals[n // 2]) / 2

    variance = sum((x - mean) ** 2 for x in sorted_vals) / max(n - 1, 1)
    std = variance ** 0.5

    q1_idx = n // 4
    q3_idx = (3 * n) // 4
    q1 = sorted_vals[q1_idx]
    q3 = sorted_vals[min(q3_idx, n - 1)]

    return {
        "count": n,
        "mean": round(mean, 4),
        "median": round(median, 4),
        "std": round(std, 4),
        "min": round(min(sorted_vals), 4),
        "max": round(max(sorted_vals), 4),
        "q1": round(q1, 4),
        "q3": round(q3, 4),
    }


def extract_metric(results: list[dict], metric_path: str) -> list[float]:
    """Extract a numeric metric from results by dot-notation path."""
    values = []
    keys = metric_path.split(".")
    for r in results:
        obj = r
        for k in keys:
            if isinstance(obj, dict):
                obj = obj.get(k)
            else:
                obj = None
                break
        if obj is not None and isinstance(obj, (int, float)):
            values.append(float(obj))
    return values


def mann_whitney_test(group_a: list[float], group_b: list[float]) -> dict:
    """Perform Mann-Whitney U test (requires scipy)."""
    if not HAS_SCIPY or len(group_a) < 2 or len(group_b) < 2:
        return {"test": "mann_whitney_u", "statistic": None, "p_value": None,
                "significant": None, "note": "Insufficient data or scipy not installed"}

    stat, p_value = scipy_stats.mannwhitneyu(group_a, group_b, alternative="two-sided")
    return {
        "test": "mann_whitney_u",
        "statistic": round(float(stat), 4),
        "p_value": round(float(p_value), 6),
        "significant": p_value < 0.05,
    }


def cliffs_delta(group_a: list[float], group_b: list[float]) -> dict:
    """Compute Cliff's delta effect size."""
    if not group_a or not group_b:
        return {"effect_size": None, "magnitude": None}

    count = 0
    for a in group_a:
        for b in group_b:
            if a > b:
                count += 1
            elif a < b:
                count -= 1

    delta = count / (len(group_a) * len(group_b))

    abs_delta = abs(delta)
    if abs_delta < 0.147:
        magnitude = "negligible"
    elif abs_delta < 0.33:
        magnitude = "small"
    elif abs_delta < 0.474:
        magnitude = "medium"
    else:
        magnitude = "large"

    return {"effect_size": round(delta, 4), "magnitude": magnitude}


def compute_failure_rates(results: list[dict]) -> dict:
    """Compute failure metrics for a set of results."""
    total = len(results)
    if total == 0:
        return {"error_rate": 0, "timeout_rate": 0, "empty_response_rate": 0}

    errors = sum(1 for r in results if not r.get("outcome", {}).get("success", True))
    timeouts = sum(1 for r in results if r.get("outcome", {}).get("timed_out", False))
    empty = sum(1 for r in results
                if not r.get("response_text") or len(r.get("response_text", "").strip()) == 0)

    return {
        "error_rate": round(errors / total, 4),
        "timeout_rate": round(timeouts / total, 4),
        "empty_response_rate": round(empty / total, 4),
        "total_runs": total,
        "errors": errors,
        "timeouts": timeouts,
        "empty_responses": empty,
    }


def generate_comparison(results: list[dict]) -> dict:
    """Generate a full comparison between LLM configurations."""
    by_llm = group_by_llm(results)

    if len(by_llm) < 2:
        return {"error": "Need results from at least 2 LLM configs to compare",
                "available_configs": list(by_llm.keys())}

    llm_names = sorted(by_llm.keys())
    comparison = {"llm_configs": llm_names, "metrics": {}, "failure_rates": {},
                  "statistical_tests": {}, "per_scenario": {}}

    # Metrics to compare
    metric_paths = [
        "metrics.response_time_ms",
        "metrics.queue_time_ms",
        "metrics.wall_time_s",
        "metrics.cost_usd",
        "metrics.agent_turns",
        "metrics.tool_calls",
        "metrics.input_tokens",
        "metrics.output_tokens",
    ]

    for metric in metric_paths:
        metric_name = metric.split(".")[-1]
        comparison["metrics"][metric_name] = {}

        groups = {}
        for llm in llm_names:
            values = extract_metric(by_llm[llm], metric)
            comparison["metrics"][metric_name][llm] = compute_summary_stats(values)
            groups[llm] = values

        # Statistical tests between first two configs
        if len(llm_names) >= 2:
            a, b = groups[llm_names[0]], groups[llm_names[1]]
            comparison["statistical_tests"][metric_name] = {
                "mann_whitney": mann_whitney_test(a, b),
                "cliffs_delta": cliffs_delta(a, b),
            }

    # Failure rates per LLM
    for llm in llm_names:
        comparison["failure_rates"][llm] = compute_failure_rates(by_llm[llm])

    # Per-scenario breakdown
    for scenario_id, scenario_results in group_by_scenario(results).items():
        scenario_by_llm = group_by_llm(scenario_results)
        comparison["per_scenario"][scenario_id] = {}
        for llm in llm_names:
            if llm in scenario_by_llm:
                wall_times = extract_metric(scenario_by_llm[llm], "metrics.wall_time_s")
                costs = extract_metric(scenario_by_llm[llm], "metrics.cost_usd")
                comparison["per_scenario"][scenario_id][llm] = {
                    "runs": len(scenario_by_llm[llm]),
                    "wall_time": compute_summary_stats(wall_times),
                    "cost": compute_summary_stats(costs),
                    "failure_rates": compute_failure_rates(scenario_by_llm[llm]),
                }

    return comparison


def generate_summary_markdown(comparison: dict) -> str:
    """Generate a markdown summary of the comparison."""
    lines = ["# Benchmark Results Summary\n"]

    llm_names = comparison.get("llm_configs", [])
    if not llm_names:
        return "# No comparison data available\n"

    lines.append(f"**Comparing**: {' vs '.join(llm_names)}\n")

    # Failure rates
    lines.append("## Reliability\n")
    lines.append("| Metric | " + " | ".join(llm_names) + " |")
    lines.append("|---|" + "|".join(["---"] * len(llm_names)) + "|")
    for metric_name in ["error_rate", "timeout_rate", "empty_response_rate"]:
        row = f"| {metric_name} |"
        for llm in llm_names:
            val = comparison.get("failure_rates", {}).get(llm, {}).get(metric_name, "N/A")
            if isinstance(val, float):
                row += f" {val:.1%} |"
            else:
                row += f" {val} |"
        lines.append(row)

    # Performance metrics
    lines.append("\n## Performance (Median)\n")
    lines.append("| Metric | " + " | ".join(llm_names) + " | Winner |")
    lines.append("|---|" + "|".join(["---"] * len(llm_names)) + "|---|")

    for metric_name, data in comparison.get("metrics", {}).items():
        medians = {}
        row = f"| {metric_name} |"
        for llm in llm_names:
            median = data.get(llm, {}).get("median")
            medians[llm] = median
            row += f" {median if median is not None else 'N/A'} |"

        # Determine winner (lower is better for time/cost metrics)
        valid_medians = {k: v for k, v in medians.items() if v is not None}
        if valid_medians:
            winner = min(valid_medians, key=valid_medians.get)
            sig = comparison.get("statistical_tests", {}).get(metric_name, {})
            p_val = sig.get("mann_whitney", {}).get("p_value")
            sig_marker = " *" if p_val is not None and p_val < 0.05 else ""
            row += f" {winner}{sig_marker} |"
        else:
            row += " N/A |"
        lines.append(row)

    lines.append("\n\\* Statistically significant (p < 0.05)\n")

    # Statistical tests
    lines.append("## Statistical Tests\n")
    lines.append("| Metric | Mann-Whitney U | p-value | Significant | Cliff's Delta | Magnitude |")
    lines.append("|---|---|---|---|---|---|")
    for metric_name, tests in comparison.get("statistical_tests", {}).items():
        mw = tests.get("mann_whitney", {})
        cd = tests.get("cliffs_delta", {})
        lines.append(
            f"| {metric_name} "
            f"| {mw.get('statistic', 'N/A')} "
            f"| {mw.get('p_value', 'N/A')} "
            f"| {'Yes' if mw.get('significant') else 'No'} "
            f"| {cd.get('effect_size', 'N/A')} "
            f"| {cd.get('magnitude', 'N/A')} |"
        )

    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description="Analyze benchmark results")
    parser.add_argument("--input-dir", required=True, help="Directory with raw result JSON files")
    parser.add_argument("--output-dir", required=True, help="Directory to write aggregated output")
    parser.add_argument("--run-id", default="", help="Benchmark run identifier")
    parser.add_argument("--llm", default="", help="LLM configuration filter")
    args = parser.parse_args()

    os.makedirs(args.output_dir, exist_ok=True)

    print(f"Loading results from: {args.input_dir}")
    results = load_results(args.input_dir)
    print(f"Loaded {len(results)} result records")

    if not results:
        print("No results found. Exiting.")
        sys.exit(0)

    # Filter by run_id if specified
    if args.run_id:
        results = [r for r in results if r.get("run_id", "").startswith(args.run_id)]
        print(f"Filtered to {len(results)} results for run_id: {args.run_id}")

    # Generate comparison
    comparison = generate_comparison(results)

    # Save comparison JSON
    comparison_file = os.path.join(args.output_dir, "comparison.json")
    with open(comparison_file, "w") as f:
        json.dump(comparison, f, indent=2)
    print(f"Comparison saved to: {comparison_file}")

    # Generate summary markdown
    summary_md = generate_summary_markdown(comparison)
    summary_file = os.path.join(args.output_dir, "summary.md")
    with open(summary_file, "w") as f:
        f.write(summary_md)
    print(f"Summary saved to: {summary_file}")

    # Save per-scenario details
    by_scenario = group_by_scenario(results)
    for scenario_id, scenario_results in by_scenario.items():
        scenario_file = os.path.join(args.output_dir, f"scenario-{scenario_id}.json")
        with open(scenario_file, "w") as f:
            json.dump(scenario_results, f, indent=2)

    print(f"Analysis complete. {len(by_scenario)} scenarios processed.")


if __name__ == "__main__":
    main()
