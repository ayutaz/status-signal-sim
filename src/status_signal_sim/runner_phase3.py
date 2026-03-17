#!/usr/bin/env python3
"""Phase 3 runner: social interaction with 80-turn date conversations.

Usage:
    # Dry-run (no LLM required)
    python -m status_signal_sim.runner_phase3 --no-llm

    # Dry-run, social_life condition (default)
    python -m status_signal_sim.runner_phase3 --no-llm --n-days 2

    # Ollama (default: gemma3:27b), social_life condition
    python -m status_signal_sim.runner_phase3 --condition social_life

    # No social life comparison
    python -m status_signal_sim.runner_phase3 --no-llm --condition no_social_life
"""

from __future__ import annotations

import sys
import traceback

from status_signal_sim.config.goods_catalog import FULL_CATALOG
from status_signal_sim.config.llm_config import (
    add_llm_args,
    create_embedder,
    model_from_args,
)
from status_signal_sim.config.personas import PHASE1_PERSONAS
from status_signal_sim.environment.simulation_loop import (
    SimulationConfig,
    SimulationResult,
    run_simulation,
)


def print_results(result: SimulationResult) -> None:
    """Print a human-readable summary of the multi-day simulation."""
    print()
    print("=" * 60)
    print("  Phase 3 Results Summary")
    print("=" * 60)

    # -- Per-day trade counts --
    total_trades = 0
    print("\n  Trades per day:")
    for day_idx, day_result in enumerate(result.daily_results):
        executed = [
            t for t in day_result.trade_history if t.get("transaction_occurred")
        ]
        day_count = len(executed)
        total_trades += day_count
        print(
            f"    Day {day_idx + 1}: {day_count} / "
            f"{len(day_result.trade_history)} orders executed"
        )
    print(
        f"    Total:  {total_trades} trades across "
        f"{len(result.daily_results)} day(s)"
    )

    # -- Price history --
    print("\n  Price history (last round per day):")
    for day_idx, day_result in enumerate(result.daily_results):
        if day_result.price_history:
            last_prices = day_result.price_history[-1]
            formatted = {
                k: f"${v:.2f}"
                for k, v in sorted(last_prices.items())
                if isinstance(v, (int, float)) and v == v  # skip NaN
            }
            print(f"    Day {day_idx + 1}: {formatted}")
        else:
            print(f"    Day {day_idx + 1}: (no trades)")

    # -- Final agent balances --
    if result.final_agents:
        consumers = [a for a in result.final_agents if a.role == "consumer"]
        print("\n  Final consumer balances:")
        for agent in consumers:
            inv_str = (
                ", ".join(f"{k}: {v}" for k, v in agent.inventory.items() if v > 0)
                or "(empty)"
            )
            print(
                f"    {agent.name:25s}  cash=${agent.cash:>10.2f}  "
                f"inventory=[{inv_str}]"
            )

    # -- Conversation info --
    if result.config.condition in ("social_life", "fixed_price"):
        print(f"\n  Social dates: {result.config.condition} condition active")
        print(f"    80-turn conversations were run each day")

    print()
    print("=" * 60)


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(
        description="Phase 3: social interaction with date conversations",
    )
    add_llm_args(parser)
    parser.add_argument(
        "--condition",
        default="social_life",
        choices=["social_life", "no_social_life", "fixed_price"],
        help="Experimental condition (default: social_life)",
    )
    parser.add_argument(
        "--n-days", type=int, default=5, help="Number of days (default: 5)"
    )
    parser.add_argument(
        "--rounds-per-day", type=int, default=5, help="Rounds per day (default: 5)"
    )
    args = parser.parse_args()

    print("=" * 60)
    print("  Status-Signal-Sim: Phase 3 Simulation")
    print("=" * 60)
    print(f"  Condition:    {args.condition}")
    print(f"  Days:         {args.n_days}")
    print(f"  Rounds/day:   {args.rounds_per_day}")
    print()

    # -- 1. Embedder --
    print("[1/3] Creating embedder...")
    try:
        embedder = create_embedder()
    except Exception as e:
        print(f"\nFATAL: {e}")
        traceback.print_exc()
        sys.exit(1)

    # -- 2. LLM --
    print("\n[2/3] Creating language model...")
    try:
        model = model_from_args(args)
    except ImportError as e:
        print(f"\nERROR: LLM client not installed: {e}")
        print(f"  -> Run 'uv add {args.api_type}' or use '--no-llm'")
        sys.exit(1)
    except Exception as e:
        print(f"\nFATAL: {e}")
        traceback.print_exc()
        sys.exit(1)

    # -- 3. Run simulation --
    goods = FULL_CATALOG
    personas = PHASE1_PERSONAS
    print(f"\n[3/3] Goods ({len(goods)}), Personas ({len(personas)})")
    if args.no_llm:
        print("  (dry-run: agents produce empty/default responses)")
    if args.condition in ("social_life", "fixed_price"):
        print("  (social interaction: 80-turn date conversations enabled)")

    config = SimulationConfig(
        condition=args.condition,
        n_days=args.n_days,
        rounds_per_day=args.rounds_per_day,
        verbose=not args.no_llm,
    )

    try:
        result = run_simulation(
            model=model,
            embedder=embedder,
            personas=personas,
            goods=goods,
            config=config,
        )
    except Exception as e:
        print(f"\nERROR during simulation: {e}")
        traceback.print_exc()
        sys.exit(1)

    print_results(result)
    print("Phase 3 complete.")


if __name__ == "__main__":
    main()
