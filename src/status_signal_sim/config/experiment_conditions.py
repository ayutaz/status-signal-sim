"""Experiment condition definitions and status good classification.

Provides the operational definitions used across the analysis pipeline:
- Three experimental conditions (social_life, no_social_life, fixed_price)
- Status good classification (Mid/High quality Clothing & Accessories)
- Category groupings for PED estimation
"""

from __future__ import annotations

import dataclasses

# ---------------------------------------------------------------------------
# Experimental conditions
# ---------------------------------------------------------------------------

ALL_CONDITIONS: list[str] = ["social_life", "no_social_life", "fixed_price"]
"""The three experimental conditions defined in the paper."""

DEFAULT_N_SEEDS: int = 10
"""Number of random seeds per condition for statistical analysis."""

DEFAULT_N_DAYS: int = 5
"""Simulation days per run."""

DEFAULT_ROUNDS_PER_DAY: int = 5
"""Trading rounds per day."""


@dataclasses.dataclass(frozen=True)
class ExperimentSpec:
    """Full specification for one experimental run."""

    condition: str
    seed: int
    n_days: int = DEFAULT_N_DAYS
    rounds_per_day: int = DEFAULT_ROUNDS_PER_DAY

    @property
    def total_rounds(self) -> int:
        return self.n_days * self.rounds_per_day

    @property
    def run_id(self) -> str:
        return f"{self.condition}_seed{self.seed:02d}"


def generate_experiment_specs(
    conditions: list[str] | None = None,
    n_seeds: int = DEFAULT_N_SEEDS,
    n_days: int = DEFAULT_N_DAYS,
    rounds_per_day: int = DEFAULT_ROUNDS_PER_DAY,
) -> list[ExperimentSpec]:
    """Generate experiment specs for all condition x seed combinations.

    Args:
        conditions: List of conditions (default: all three).
        n_seeds: Number of seeds per condition.
        n_days: Simulation days.
        rounds_per_day: Trading rounds per day.

    Returns:
        List of ExperimentSpec objects.
    """
    if conditions is None:
        conditions = ALL_CONDITIONS
    return [
        ExperimentSpec(
            condition=cond, seed=seed,
            n_days=n_days, rounds_per_day=rounds_per_day,
        )
        for cond in conditions
        for seed in range(1, n_seeds + 1)
    ]


# ---------------------------------------------------------------------------
# Status good classification
# ---------------------------------------------------------------------------

#: Items classified as "status goods" (Mid/High quality Clothing & Accessories).
STATUS_GOOD_IDS: set[str] = {
    # Mid-quality
    "Designer Jeans",
    "Longchamp Bag",
    # High-quality
    "Armani Suit",
    "Chanel Handbag",
    "Rolex Watch",
    "Labubu Doll",
}

#: Items that are NOT status goods.
NON_STATUS_GOOD_IDS: set[str] = {
    # Food (all qualities)
    "Street Taco", "Restaurant Dinner", "Fine Dining",
    # Gadgets (all qualities)
    "USB Power Bank", "Wireless Earbuds", "Macbook Laptop",
    # Low-quality Clothing & Accessories
    "Basic T-Shirt", "Beanie Baby",
}


def is_status_good(item_id: str) -> bool:
    """Check if an item is classified as a status good."""
    return item_id in STATUS_GOOD_IDS


# ---------------------------------------------------------------------------
# PED category groupings
# ---------------------------------------------------------------------------

PED_CATEGORIES: dict[str, set[str]] = {
    "Food": {"Street Taco", "Restaurant Dinner", "Fine Dining"},
    "Gadgets": {"USB Power Bank", "Wireless Earbuds", "Macbook Laptop"},
    "Low Clothing & Accessories": {"Basic T-Shirt", "Beanie Baby"},
    "Mid/High Clothing & Accessories": {
        "Designer Jeans", "Longchamp Bag",
        "Armani Suit", "Chanel Handbag", "Rolex Watch",
    },
    "Labubu": {"Labubu Doll"},
}
"""Category groupings for PED estimation (price elasticity of demand)."""
