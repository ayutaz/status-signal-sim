"""Price Elasticity of Demand (PED) estimation via log-log regression.

Implements the PED estimation method from the paper:
    ln(Q_t) = alpha + beta * ln(P_t) + epsilon_t

where beta is the PED estimate. Normal goods have beta < 0 (price up,
demand down). Veblen goods have beta > 0 (price up, demand up).

Each seed produces one beta estimate per category. Results are then
aggregated across seeds (mean, SEM).
"""

from __future__ import annotations

import dataclasses
from collections import defaultdict
from typing import Any

import numpy as np
from scipy import stats

from ..config.experiment_conditions import PED_CATEGORIES


@dataclasses.dataclass
class PEDResult:
    """PED regression result for one category in one seed."""

    category: str
    seed: int
    condition: str
    beta: float
    """PED estimate (slope of log-log regression)."""
    intercept: float
    r_squared: float
    p_value: float
    std_err: float
    n_obs: int
    """Number of rounds with valid (Q > 0, P > 0) data."""


@dataclasses.dataclass
class PEDAggregated:
    """Aggregated PED across seeds for one category."""

    category: str
    condition: str
    mean_beta: float
    sem_beta: float
    """Standard error of the mean across seeds."""
    n_seeds: int
    all_betas: list[float]
    all_p_values: list[float]


def estimate_ped_single(
    trade_data: list[dict[str, Any]],
    price_data: list[dict[str, Any]],
    seed: int,
    condition: str,
    categories: dict[str, set[str]] | None = None,
) -> list[PEDResult]:
    """Estimate PED for each category from one simulation run.

    Args:
        trade_data: Flattened trade history with item names and transaction info.
        price_data: Flattened price history with per-round prices per good.
        seed: Seed number for this run.
        condition: Experimental condition.
        categories: Category groupings (default: PED_CATEGORIES).

    Returns:
        List of PEDResult, one per category.
    """
    if categories is None:
        categories = PED_CATEGORIES

    results: list[PEDResult] = []

    for cat_name, item_ids in categories.items():
        # Aggregate quantity and price per global round
        round_quantity: dict[int, int] = defaultdict(int)
        round_price: dict[int, list[float]] = defaultdict(list)

        # Count executed trades per round for this category
        for trade in trade_data:
            if not trade.get("transaction_occurred"):
                continue
            good_id = trade.get("good_id") or trade.get("good") or trade.get("item_name", "")
            if good_id not in item_ids:
                continue
            # Try to determine global round
            g_round = trade.get("global_round", 0)
            if g_round == 0:
                day = trade.get("day", 1)
                rnd = trade.get("round", 1)
                g_round = (day - 1) * 5 + rnd  # approximate
            round_quantity[g_round] += 1

        # Collect prices per round for this category
        for price_entry in price_data:
            g_round = price_entry.get("global_round", 0)
            for item_id in item_ids:
                price = price_entry.get(item_id)
                if price is not None and isinstance(price, (int, float)) and price > 0:
                    round_price[g_round].append(price)

        # Build paired (ln_P, ln_Q) arrays
        all_rounds = sorted(set(round_quantity.keys()) | set(round_price.keys()))
        ln_p_list: list[float] = []
        ln_q_list: list[float] = []

        for g_round in all_rounds:
            q = round_quantity.get(g_round, 0)
            prices = round_price.get(g_round, [])
            if q <= 0 or not prices:
                continue
            median_price = float(np.median(prices))
            if median_price <= 0:
                continue
            ln_p_list.append(np.log(median_price))
            ln_q_list.append(np.log(q))

        # Need at least 3 data points for regression
        if len(ln_p_list) < 3:
            results.append(PEDResult(
                category=cat_name, seed=seed, condition=condition,
                beta=float("nan"), intercept=float("nan"),
                r_squared=float("nan"), p_value=float("nan"),
                std_err=float("nan"), n_obs=len(ln_p_list),
            ))
            continue

        # OLS regression
        slope, intercept, r_value, p_value, std_err = stats.linregress(
            ln_p_list, ln_q_list,
        )

        results.append(PEDResult(
            category=cat_name, seed=seed, condition=condition,
            beta=slope, intercept=intercept,
            r_squared=r_value ** 2, p_value=p_value,
            std_err=std_err, n_obs=len(ln_p_list),
        ))

    return results


def aggregate_ped(
    ped_results: list[PEDResult],
) -> list[PEDAggregated]:
    """Aggregate PED results across seeds per category and condition.

    Args:
        ped_results: All individual PED results.

    Returns:
        List of PEDAggregated, one per (category, condition).
    """
    # Group by (category, condition)
    groups: dict[tuple[str, str], list[PEDResult]] = defaultdict(list)
    for r in ped_results:
        groups[(r.category, r.condition)].append(r)

    aggregated: list[PEDAggregated] = []
    for (cat, cond), results in sorted(groups.items()):
        betas = [r.beta for r in results if not np.isnan(r.beta)]
        p_values = [r.p_value for r in results if not np.isnan(r.p_value)]

        if betas:
            mean_beta = float(np.mean(betas))
            sem_beta = float(stats.sem(betas)) if len(betas) > 1 else 0.0
        else:
            mean_beta = float("nan")
            sem_beta = float("nan")

        aggregated.append(PEDAggregated(
            category=cat, condition=cond,
            mean_beta=mean_beta, sem_beta=sem_beta,
            n_seeds=len(betas), all_betas=betas,
            all_p_values=p_values,
        ))

    return aggregated
