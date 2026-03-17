"""Full analysis pipeline for simulation results.

Orchestrates:
1. Status ratio computation per run
2. PED estimation per run
3. Aggregation across seeds
4. Statistical comparison between conditions
5. Visualization generation
6. Summary report

Usage::

    from status_signal_sim.analysis.pipeline import run_analysis_pipeline
    report = run_analysis_pipeline(batch_result, output_dir="results/")
"""

from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path
from typing import Any

from ..environment.batch_runner import BatchResult
from .condition_comparison import compare_conditions, compute_status_ratios
from .ped_estimation import PEDAggregated, aggregate_ped, estimate_ped_single
from .visualization import (
    plot_ped_summary,
    plot_price_heatmap,
    plot_status_ratio_bars,
)


def run_analysis_pipeline(
    batch_result: BatchResult,
    output_dir: str | Path = "results",
) -> dict[str, Any]:
    """Run the complete analysis pipeline on batch results.

    Args:
        batch_result: Aggregated results from run_batch().
        output_dir: Directory for figures and reports.

    Returns:
        Summary report as a dict.
    """
    output_dir = Path(output_dir)
    figures_dir = output_dir / "figures"
    figures_dir.mkdir(parents=True, exist_ok=True)

    report: dict[str, Any] = {}

    # -- 1. Compute status ratios per run --
    print("[1/5] Computing status ratios...")
    status_ratios_by_condition: dict[str, list[float]] = defaultdict(list)
    bid_ratios_by_condition: dict[str, list[float]] = defaultdict(list)

    for run in batch_result.runs:
        ratios = compute_status_ratios(run.trade_data)
        status_ratios_by_condition[run.spec.condition].append(
            ratios["status_purchase_ratio"]
        )
        bid_ratios_by_condition[run.spec.condition].append(
            ratios["status_bid_ratio"]
        )

    report["status_ratios"] = {
        cond: {
            "mean_purchase": float(__import__("numpy").mean(vals)),
            "sem_purchase": float(
                __import__("numpy").std(vals, ddof=1) / __import__("numpy").sqrt(len(vals))
            ) if len(vals) > 1 else 0.0,
            "mean_bid": float(__import__("numpy").mean(bid_ratios_by_condition.get(cond, [0]))),
            "n_seeds": len(vals),
        }
        for cond, vals in status_ratios_by_condition.items()
    }

    # -- 2. PED estimation --
    print("[2/5] Estimating PED...")
    all_ped_results = []
    for run in batch_result.runs:
        ped_results = estimate_ped_single(
            run.trade_data, run.price_data,
            seed=run.spec.seed, condition=run.spec.condition,
        )
        all_ped_results.extend(ped_results)

    ped_aggregated = aggregate_ped(all_ped_results)
    report["ped"] = {
        f"{r.category}_{r.condition}": {
            "mean_beta": r.mean_beta,
            "sem_beta": r.sem_beta,
            "n_seeds": r.n_seeds,
        }
        for r in ped_aggregated
    }

    # -- 3. Statistical comparisons --
    print("[3/5] Running statistical comparisons...")
    comparisons_purchase = compare_conditions(
        "status_purchase_ratio", dict(status_ratios_by_condition),
    )
    comparisons_bid = compare_conditions(
        "status_bid_ratio", dict(bid_ratios_by_condition),
    )
    report["comparisons"] = [
        {
            "metric": c.metric,
            "groups": f"{c.group_a} vs {c.group_b}",
            "test": c.test_type,
            "p_value": c.p_value,
            "p_corrected": c.p_value_corrected,
            "significance": c.significance,
            "cohens_d": c.cohens_d,
        }
        for c in comparisons_purchase + comparisons_bid
    ]

    # -- 4. Visualizations --
    print("[4/5] Generating visualizations...")

    # Status ratio bar charts
    if status_ratios_by_condition:
        fig = plot_status_ratio_bars(
            dict(status_ratios_by_condition),
            metric_name="Status Purchase Ratio (%)",
            comparisons=comparisons_purchase,
            output_path=figures_dir / "status_purchase_ratio.png",
        )
        plt_close(fig)

        fig = plot_status_ratio_bars(
            dict(bid_ratios_by_condition),
            metric_name="Status Bid Ratio (%)",
            comparisons=comparisons_bid,
            output_path=figures_dir / "status_bid_ratio.png",
        )
        plt_close(fig)

    # Price heatmaps (one per condition, using first seed)
    for condition in status_ratios_by_condition.keys():
        runs = batch_result.get_runs_by_condition(condition)
        if runs:
            fig = plot_price_heatmap(
                runs[0].price_data,
                condition=condition,
                output_path=figures_dir / f"price_heatmap_{condition}.png",
            )
            plt_close(fig)

    # PED summary
    for condition in status_ratios_by_condition.keys():
        cond_ped = [r for r in ped_aggregated if r.condition == condition]
        if cond_ped:
            fig = plot_ped_summary(
                cond_ped,
                condition=condition,
                output_path=figures_dir / f"ped_summary_{condition}.png",
            )
            plt_close(fig)

    # -- 5. Save report --
    print("[5/5] Saving report...")
    report_path = output_dir / "analysis_report.json"
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, default=_json_default)

    print(f"\nAnalysis complete. Report saved to {report_path}")
    return report


def plt_close(fig) -> None:
    """Close a matplotlib figure to free memory."""
    import matplotlib.pyplot as plt
    plt.close(fig)


def _json_default(obj: Any) -> Any:
    """JSON serialization fallback for numpy types."""
    import numpy as np
    if isinstance(obj, (np.integer,)):
        return int(obj)
    if isinstance(obj, (np.floating,)):
        return float(obj)
    if isinstance(obj, np.ndarray):
        return obj.tolist()
    return str(obj)
