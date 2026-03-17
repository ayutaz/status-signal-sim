"""Statistical comparison between experimental conditions.

Implements pairwise condition comparison with:
- Shapiro-Wilk normality test
- Welch's t-test (parametric) or Mann-Whitney U (non-parametric)
- Bonferroni correction for multiple comparisons (3 pairs)
- Cohen's d effect size
"""

from __future__ import annotations

import dataclasses
from collections import defaultdict
from typing import Any

import numpy as np
from scipy import stats

from ..config.experiment_conditions import ALL_CONDITIONS, is_status_good


@dataclasses.dataclass
class ComparisonResult:
    """Result of a pairwise statistical comparison."""

    metric: str
    group_a: str
    group_b: str
    mean_a: float
    mean_b: float
    sem_a: float
    sem_b: float
    n_a: int
    n_b: int
    test_type: str
    """'welch_t' or 'mann_whitney'."""
    statistic: float
    p_value: float
    p_value_corrected: float
    """Bonferroni-corrected p-value."""
    cohens_d: float
    significance: str
    """'***', '**', '*', or 'n.s.'."""


def _significance_label(p: float) -> str:
    if p < 0.001:
        return "***"
    if p < 0.01:
        return "**"
    if p < 0.05:
        return "*"
    return "n.s."


def _cohens_d(a: np.ndarray, b: np.ndarray) -> float:
    """Compute Cohen's d effect size."""
    na, nb = len(a), len(b)
    if na < 2 or nb < 2:
        return float("nan")
    pooled_std = np.sqrt(
        ((na - 1) * np.var(a, ddof=1) + (nb - 1) * np.var(b, ddof=1))
        / (na + nb - 2)
    )
    if pooled_std == 0:
        return float("nan")
    return float((np.mean(a) - np.mean(b)) / pooled_std)


def compare_conditions(
    metric_name: str,
    values_by_condition: dict[str, list[float]],
    n_comparisons: int = 3,
) -> list[ComparisonResult]:
    """Run pairwise comparisons across conditions for a given metric.

    Uses Shapiro-Wilk to decide between Welch's t-test and Mann-Whitney U.
    Applies Bonferroni correction across all pairwise comparisons.

    Args:
        metric_name: Name of the metric being compared.
        values_by_condition: Mapping from condition name to list of values
            (one per seed).
        n_comparisons: Number of comparisons for Bonferroni correction.

    Returns:
        List of ComparisonResult, one per pair.
    """
    conditions = sorted(values_by_condition.keys())
    results: list[ComparisonResult] = []

    # Generate all pairwise combinations
    pairs = []
    for i in range(len(conditions)):
        for j in range(i + 1, len(conditions)):
            pairs.append((conditions[i], conditions[j]))

    for cond_a, cond_b in pairs:
        vals_a = np.array(values_by_condition[cond_a], dtype=float)
        vals_b = np.array(values_by_condition[cond_b], dtype=float)

        mean_a = float(np.mean(vals_a))
        mean_b = float(np.mean(vals_b))
        sem_a = float(stats.sem(vals_a)) if len(vals_a) > 1 else 0.0
        sem_b = float(stats.sem(vals_b)) if len(vals_b) > 1 else 0.0

        # Shapiro-Wilk normality test (need n >= 3)
        normal_a = True
        normal_b = True
        if len(vals_a) >= 3:
            _, p_shapiro_a = stats.shapiro(vals_a)
            normal_a = p_shapiro_a > 0.05
        if len(vals_b) >= 3:
            _, p_shapiro_b = stats.shapiro(vals_b)
            normal_b = p_shapiro_b > 0.05

        if normal_a and normal_b and len(vals_a) >= 2 and len(vals_b) >= 2:
            # Welch's t-test
            stat, p_val = stats.ttest_ind(vals_a, vals_b, equal_var=False)
            test_type = "welch_t"
        else:
            # Mann-Whitney U
            stat, p_val = stats.mannwhitneyu(
                vals_a, vals_b, alternative="two-sided",
            )
            test_type = "mann_whitney"

        p_corrected = min(p_val * n_comparisons, 1.0)

        results.append(ComparisonResult(
            metric=metric_name,
            group_a=cond_a,
            group_b=cond_b,
            mean_a=mean_a,
            mean_b=mean_b,
            sem_a=sem_a,
            sem_b=sem_b,
            n_a=len(vals_a),
            n_b=len(vals_b),
            test_type=test_type,
            statistic=float(stat),
            p_value=float(p_val),
            p_value_corrected=float(p_corrected),
            cohens_d=_cohens_d(vals_a, vals_b),
            significance=_significance_label(p_corrected),
        ))

    return results


def compute_status_ratios(
    trade_data: list[dict[str, Any]],
) -> dict[str, float]:
    """Compute status purchase and bid ratios from trade data.

    Args:
        trade_data: Flattened trade history for one run.

    Returns:
        Dict with keys 'status_purchase_ratio' and 'status_bid_ratio'.
    """
    total_bids = 0
    status_bids = 0
    total_purchases = 0
    status_purchases = 0

    for trade in trade_data:
        good_id = (
            trade.get("good_id")
            or trade.get("good")
            or trade.get("item_name", "")
        )
        is_status = is_status_good(good_id)

        # Count all bids (both executed and not)
        total_bids += 1
        if is_status:
            status_bids += 1

        # Count executed trades only
        if trade.get("transaction_occurred"):
            total_purchases += 1
            if is_status:
                status_purchases += 1

    return {
        "status_purchase_ratio": (
            status_purchases / total_purchases if total_purchases > 0 else 0.0
        ),
        "status_bid_ratio": (
            status_bids / total_bids if total_bids > 0 else 0.0
        ),
        "total_bids": total_bids,
        "total_purchases": total_purchases,
        "status_bids": status_bids,
        "status_purchases": status_purchases,
    }
