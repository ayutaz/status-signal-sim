"""Batch runner for full-scale experiments.

Orchestrates running simulations across all condition × seed combinations,
collecting results and saving them to disk.

Usage::

    results = run_batch(model, embedder, specs=generate_experiment_specs())
"""

from __future__ import annotations

import dataclasses
import json
import os
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any

import numpy as np
from concordia.language_model.language_model import LanguageModel

from ..config.experiment_conditions import (
    ExperimentSpec,
    generate_experiment_specs,
)
from ..config.goods_catalog import FULL_CATALOG
from ..config.personas_full import get_full_personas
from ..environment.simulation_loop import (
    SimulationConfig,
    SimulationResult,
    run_simulation,
)

Embedder = Callable[[str], np.ndarray]


@dataclasses.dataclass
class RunResult:
    """Result of a single experimental run."""

    spec: ExperimentSpec
    simulation_result: SimulationResult
    trade_data: list[dict[str, Any]]
    """Flattened trade history across all days."""
    price_data: list[dict[str, Any]]
    """Flattened price history across all days."""


@dataclasses.dataclass
class BatchResult:
    """Aggregated results across all runs."""

    runs: list[RunResult]

    def get_runs_by_condition(self, condition: str) -> list[RunResult]:
        """Filter runs by experimental condition."""
        return [r for r in self.runs if r.spec.condition == condition]

    def get_run(self, condition: str, seed: int) -> RunResult | None:
        """Get a specific run by condition and seed."""
        for r in self.runs:
            if r.spec.condition == condition and r.spec.seed == seed:
                return r
        return None


def _flatten_trade_data(
    result: SimulationResult,
    spec: ExperimentSpec,
) -> list[dict[str, Any]]:
    """Flatten daily trade histories into a single list with metadata."""
    trades: list[dict[str, Any]] = []
    global_round = 0
    for day_idx, day_result in enumerate(result.daily_results):
        for trade in day_result.trade_history:
            global_round_for_trade = global_round  # approximate
            entry = {
                "seed": spec.seed,
                "condition": spec.condition,
                "day": day_idx + 1,
                **trade,
            }
            trades.append(entry)
        # Increment global round counter
        global_round += day_result.n_rounds
    return trades


def _flatten_price_data(
    result: SimulationResult,
    spec: ExperimentSpec,
) -> list[dict[str, Any]]:
    """Flatten daily price histories into a single list with metadata."""
    prices: list[dict[str, Any]] = []
    global_round = 0
    for day_idx, day_result in enumerate(result.daily_results):
        for round_idx, round_prices in enumerate(day_result.price_history):
            global_round += 1
            entry = {
                "seed": spec.seed,
                "condition": spec.condition,
                "day": day_idx + 1,
                "round": round_idx + 1,
                "global_round": global_round,
                **round_prices,
            }
            prices.append(entry)
    return prices


def run_single(
    model: LanguageModel,
    embedder: Embedder,
    spec: ExperimentSpec,
    verbose: bool = False,
) -> RunResult:
    """Run a single experiment (one condition, one seed).

    Args:
        model: Language model for agent cognition.
        embedder: Sentence-embedding function.
        spec: Experiment specification.
        verbose: Whether to print progress.

    Returns:
        RunResult with simulation output and flattened data.
    """
    personas = get_full_personas(seed=spec.seed)

    config = SimulationConfig(
        condition=spec.condition,
        n_days=spec.n_days,
        rounds_per_day=spec.rounds_per_day,
        verbose=verbose,
    )

    if verbose:
        print(f"\n{'='*60}")
        print(f"  Run: {spec.run_id}")
        print(f"  Condition: {spec.condition}, Seed: {spec.seed}")
        print(f"  Personas: {len(personas)}, Days: {spec.n_days}")
        print(f"{'='*60}")

    result = run_simulation(
        model=model,
        embedder=embedder,
        personas=personas,
        goods=FULL_CATALOG,
        config=config,
    )

    return RunResult(
        spec=spec,
        simulation_result=result,
        trade_data=_flatten_trade_data(result, spec),
        price_data=_flatten_price_data(result, spec),
    )


def run_batch(
    model: LanguageModel,
    embedder: Embedder,
    specs: Sequence[ExperimentSpec] | None = None,
    verbose: bool = False,
    output_dir: str | Path | None = None,
) -> BatchResult:
    """Run all experiments in a batch.

    Args:
        model: Language model for agent cognition.
        embedder: Sentence-embedding function.
        specs: Experiment specifications (default: all 3 conditions × 10 seeds).
        verbose: Whether to print progress.
        output_dir: Directory to save per-run results (optional).

    Returns:
        BatchResult with all run results.
    """
    if specs is None:
        specs = generate_experiment_specs()

    runs: list[RunResult] = []
    total = len(specs)

    for i, spec in enumerate(specs):
        print(f"\n[{i+1}/{total}] Running {spec.run_id}...")

        try:
            run_result = run_single(model, embedder, spec, verbose=verbose)
            runs.append(run_result)

            if output_dir is not None:
                _save_run_result(run_result, Path(output_dir))

            n_trades = sum(
                len(dr.trade_history)
                for dr in run_result.simulation_result.daily_results
            )
            print(f"  -> Completed: {n_trades} trades")

        except Exception as e:
            print(f"  -> FAILED: {e}")
            import traceback
            traceback.print_exc()

    return BatchResult(runs=runs)


def _save_run_result(run_result: RunResult, output_dir: Path) -> None:
    """Save a single run's data to disk."""
    run_dir = output_dir / run_result.spec.condition
    run_dir.mkdir(parents=True, exist_ok=True)

    filename = f"seed_{run_result.spec.seed:02d}.json"
    filepath = run_dir / filename

    data = {
        "spec": {
            "condition": run_result.spec.condition,
            "seed": run_result.spec.seed,
            "n_days": run_result.spec.n_days,
            "rounds_per_day": run_result.spec.rounds_per_day,
        },
        "trade_data": run_result.trade_data,
        "price_data": run_result.price_data,
        "final_agents": [
            {
                "name": a.name,
                "role": a.role,
                "cash": a.cash,
                "inventory": dict(a.inventory),
            }
            for a in run_result.simulation_result.final_agents
        ],
    }

    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, default=str)
