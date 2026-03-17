"""Visualization for simulation results.

Generates publication-quality figures including:
- Price heatmaps (item × round)
- Bar charts with SEM error bars and significance markers
- PED summary tables
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")  # Non-interactive backend
import matplotlib.pyplot as plt
import numpy as np

from .condition_comparison import ComparisonResult
from .ped_estimation import PEDAggregated

# Style defaults
CONDITION_COLORS = {
    "social_life": "#4C72B0",
    "no_social_life": "#808080",
    "fixed_price": "#DD8452",
}
CONDITION_LABELS = {
    "social_life": "Social Life",
    "no_social_life": "No Social Life",
    "fixed_price": "Fixed Price",
}


def plot_status_ratio_bars(
    ratios_by_condition: dict[str, list[float]],
    metric_name: str = "Status Purchase Ratio",
    comparisons: list[ComparisonResult] | None = None,
    output_path: str | Path | None = None,
) -> plt.Figure:
    """Create a bar chart of status ratios across conditions.

    Args:
        ratios_by_condition: Condition → list of per-seed ratio values.
        metric_name: Label for the y-axis.
        comparisons: Optional comparison results for significance markers.
        output_path: If provided, save figure to this path.

    Returns:
        The matplotlib Figure object.
    """
    conditions = ["social_life", "no_social_life", "fixed_price"]
    conditions = [c for c in conditions if c in ratios_by_condition]

    means = [np.mean(ratios_by_condition[c]) for c in conditions]
    sems = [
        np.std(ratios_by_condition[c], ddof=1) / np.sqrt(len(ratios_by_condition[c]))
        if len(ratios_by_condition[c]) > 1 else 0.0
        for c in conditions
    ]

    fig, ax = plt.subplots(figsize=(8, 5))
    x = np.arange(len(conditions))
    colors = [CONDITION_COLORS.get(c, "#999999") for c in conditions]
    labels = [CONDITION_LABELS.get(c, c) for c in conditions]

    bars = ax.bar(x, means, yerr=sems, capsize=5, color=colors, edgecolor="black", linewidth=0.8)

    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylabel(metric_name)
    ax.set_title(metric_name)
    ax.set_ylim(bottom=0)

    # Add significance markers
    if comparisons:
        _add_significance_brackets(ax, conditions, comparisons, max(means) + max(sems))

    plt.tight_layout()

    if output_path is not None:
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(output_path, dpi=150, bbox_inches="tight")

    return fig


def _add_significance_brackets(
    ax: plt.Axes,
    conditions: list[str],
    comparisons: list[ComparisonResult],
    y_start: float,
) -> None:
    """Add significance brackets above bars."""
    y_offset = y_start * 0.08
    for i, comp in enumerate(comparisons):
        if comp.significance == "n.s.":
            continue
        try:
            idx_a = conditions.index(comp.group_a)
            idx_b = conditions.index(comp.group_b)
        except ValueError:
            continue

        y = y_start + y_offset * (i + 1)
        ax.plot([idx_a, idx_a, idx_b, idx_b], [y - y_offset * 0.3, y, y, y - y_offset * 0.3],
                color="black", linewidth=1)
        ax.text((idx_a + idx_b) / 2, y, comp.significance,
                ha="center", va="bottom", fontsize=10)


def plot_price_heatmap(
    price_data: list[dict[str, Any]],
    condition: str,
    output_path: str | Path | None = None,
) -> plt.Figure:
    """Create a price heatmap (items × global rounds).

    Args:
        price_data: Flattened price history with global_round and item prices.
        condition: Condition name for the title.
        output_path: If provided, save figure to this path.

    Returns:
        The matplotlib Figure object.
    """
    if not price_data:
        fig, ax = plt.subplots()
        ax.text(0.5, 0.5, "No price data", ha="center", va="center")
        return fig

    # Collect all item names and rounds
    item_names: set[str] = set()
    rounds: set[int] = set()
    for entry in price_data:
        g_round = entry.get("global_round", 0)
        rounds.add(g_round)
        for key, val in entry.items():
            if key not in ("seed", "condition", "day", "round", "global_round"):
                if isinstance(val, (int, float)):
                    item_names.add(key)

    items_sorted = sorted(item_names)
    rounds_sorted = sorted(rounds)

    if not items_sorted or not rounds_sorted:
        fig, ax = plt.subplots()
        ax.text(0.5, 0.5, "No price data", ha="center", va="center")
        return fig

    # Build matrix
    matrix = np.full((len(items_sorted), len(rounds_sorted)), np.nan)
    item_idx = {name: i for i, name in enumerate(items_sorted)}
    round_idx = {r: j for j, r in enumerate(rounds_sorted)}

    for entry in price_data:
        g_round = entry.get("global_round", 0)
        j = round_idx.get(g_round)
        if j is None:
            continue
        for item_name in items_sorted:
            price = entry.get(item_name)
            if price is not None and isinstance(price, (int, float)):
                matrix[item_idx[item_name], j] = price

    fig, ax = plt.subplots(figsize=(12, max(6, len(items_sorted) * 0.5)))

    from matplotlib.colors import LogNorm
    valid = matrix[~np.isnan(matrix)]
    if len(valid) > 0 and np.min(valid) > 0:
        norm = LogNorm(vmin=max(np.min(valid), 1), vmax=np.max(valid))
    else:
        norm = None

    im = ax.imshow(matrix, aspect="auto", cmap="viridis", norm=norm, interpolation="nearest")
    ax.set_yticks(range(len(items_sorted)))
    ax.set_yticklabels(items_sorted, fontsize=8)
    ax.set_xticks(range(len(rounds_sorted)))
    ax.set_xticklabels(rounds_sorted, fontsize=7)
    ax.set_xlabel("Global Round")
    ax.set_ylabel("Item")
    ax.set_title(f"Price Heatmap — {CONDITION_LABELS.get(condition, condition)}")

    plt.colorbar(im, ax=ax, label="Price ($)")
    plt.tight_layout()

    if output_path is not None:
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(output_path, dpi=150, bbox_inches="tight")

    return fig


def plot_ped_summary(
    ped_results: list[PEDAggregated],
    condition: str | None = None,
    output_path: str | Path | None = None,
) -> plt.Figure:
    """Create a bar chart summarizing PED estimates by category.

    Args:
        ped_results: Aggregated PED results.
        condition: Filter to a specific condition (or show all).
        output_path: If provided, save figure to this path.

    Returns:
        The matplotlib Figure object.
    """
    if condition:
        ped_results = [r for r in ped_results if r.condition == condition]

    if not ped_results:
        fig, ax = plt.subplots()
        ax.text(0.5, 0.5, "No PED data", ha="center", va="center")
        return fig

    categories = [r.category for r in ped_results]
    betas = [r.mean_beta for r in ped_results]
    sems = [r.sem_beta for r in ped_results]

    fig, ax = plt.subplots(figsize=(10, 5))
    x = np.arange(len(categories))
    colors = ["#E74C3C" if b > 0 else "#3498DB" for b in betas]

    ax.bar(x, betas, yerr=sems, capsize=4, color=colors, edgecolor="black", linewidth=0.8)
    ax.axhline(y=0, color="black", linewidth=0.5, linestyle="--")
    ax.set_xticks(x)
    ax.set_xticklabels(categories, rotation=30, ha="right", fontsize=9)
    ax.set_ylabel("PED (beta)")
    title = "Price Elasticity of Demand"
    if condition:
        title += f" — {CONDITION_LABELS.get(condition, condition)}"
    ax.set_title(title)

    plt.tight_layout()

    if output_path is not None:
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(output_path, dpi=150, bbox_inches="tight")

    return fig
