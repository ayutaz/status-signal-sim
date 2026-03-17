"""Mixed Gaussian wealth distribution matching the paper's bimodal specification.

The paper (Cross et al., 2026) uses a mixed distribution with two sub-populations:
  - ~80% "poor" agents:  mu ~500,    sigma ~200,    clipped to min 100
  - ~20% "rich" agents:  mu ~100_000, sigma ~30_000, clipped to min 10_000

This module provides sampling utilities and a helper to assign sampled wealth
values to existing Persona objects.
"""

from __future__ import annotations

from dataclasses import replace

import numpy as np

from ..config.personas import Persona

# ---------------------------------------------------------------------------
# Distribution parameters -- tweak here for sensitivity analysis
# ---------------------------------------------------------------------------

WEALTH_PARAMS: dict[str, dict[str, float]] = {
    "poor": {
        "mu": 500.0,
        "sigma": 200.0,
        "clip_min": 100.0,
        "weight": 0.8,
    },
    "rich": {
        "mu": 100_000.0,
        "sigma": 30_000.0,
        "clip_min": 10_000.0,
        "weight": 0.2,
    },
}


# ---------------------------------------------------------------------------
# Sampling
# ---------------------------------------------------------------------------


def sample_wealth(n: int, seed: int | None = None) -> list[float]:
    """Sample *n* wealth values from the mixed Gaussian distribution.

    Args:
        n: Number of values to draw.
        seed: Optional RNG seed for reproducibility.

    Returns:
        A list of floats rounded to 2 decimal places.
    """
    rng = np.random.default_rng(seed)

    poor = WEALTH_PARAMS["poor"]
    rich = WEALTH_PARAMS["rich"]

    # Determine how many agents fall into each sub-population.
    is_rich = rng.random(n) < rich["weight"]
    n_rich = int(is_rich.sum())
    n_poor = n - n_rich

    # Draw from each Gaussian, then clip.
    poor_vals = np.clip(
        rng.normal(poor["mu"], poor["sigma"], size=n_poor),
        a_min=poor["clip_min"],
        a_max=None,
    )
    rich_vals = np.clip(
        rng.normal(rich["mu"], rich["sigma"], size=n_rich),
        a_min=rich["clip_min"],
        a_max=None,
    )

    # Interleave back into original order.
    result = np.empty(n, dtype=np.float64)
    result[~is_rich] = poor_vals
    result[is_rich] = rich_vals

    return [round(float(v), 2) for v in result]


# ---------------------------------------------------------------------------
# Persona integration
# ---------------------------------------------------------------------------


def assign_wealth_to_personas(
    personas: list[Persona],
    seed: int | None = None,
) -> list[Persona]:
    """Return new Persona copies whose *initial_cash* comes from the wealth distribution.

    The original objects are not mutated; ``dataclasses.replace`` is used to
    produce fresh copies.

    Args:
        personas: Source persona list (length determines sample size).
        seed: Optional RNG seed forwarded to :func:`sample_wealth`.

    Returns:
        A new list of Persona objects with sampled ``initial_cash`` values.
    """
    wealth_values = sample_wealth(len(personas), seed=seed)
    return [
        replace(p, initial_cash=w) for p, w in zip(personas, wealth_values)
    ]
