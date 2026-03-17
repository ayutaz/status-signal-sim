#!/usr/bin/env python3
"""Phase 5a runner: influencer intervention experiment.

Runs a Phase 4 baseline (5 days), then injects an influencer agent
and subculture items for Days 6-10.

Usage:
    # Dry-run
    python -m status_signal_sim.runner_phase5a --no-llm --subculture hipster --base-days 1 --intervention-days 1

    # Full run
    python -m status_signal_sim.runner_phase5a --subculture hipster
"""

from __future__ import annotations

import sys
import traceback

from status_signal_sim.config.goods_catalog import FULL_CATALOG
from status_signal_sim.config.llm_config import add_llm_args, create_embedder, model_from_args
from status_signal_sim.config.personas import PHASE1_PERSONAS
from status_signal_sim.environment.intervention import (
    InterventionConfig,
    run_intervention,
)
from status_signal_sim.environment.simulation_loop import (
    SimulationConfig,
    run_simulation,
)


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(
        description="Phase 5a: influencer intervention experiment",
    )
    add_llm_args(parser)
    parser.add_argument(
        "--subculture",
        default="hipster",
        choices=["hipster", "streetwear"],
        help="Subculture condition (default: hipster)",
    )
    parser.add_argument(
        "--base-days", type=int, default=5,
        help="Number of baseline days (default: 5)",
    )
    parser.add_argument(
        "--intervention-days", type=int, default=5,
        help="Number of intervention days (default: 5)",
    )
    parser.add_argument(
        "--rounds-per-day", type=int, default=5,
        help="Rounds per day (default: 5)",
    )
    args = parser.parse_args()

    print("=" * 60)
    print("  Status-Signal-Sim: Phase 5a Influencer Intervention")
    print("=" * 60)
    print(f"  Subculture:         {args.subculture}")
    print(f"  Baseline days:      {args.base_days}")
    print(f"  Intervention days:  {args.intervention_days}")
    print(f"  Rounds/day:         {args.rounds_per_day}")
    print()

    # -- 1. Setup --
    print("[1/4] Creating embedder...")
    try:
        embedder = create_embedder()
    except Exception as e:
        print(f"\nFATAL: {e}")
        traceback.print_exc()
        sys.exit(1)

    print("\n[2/4] Creating language model...")
    try:
        model = model_from_args(args)
    except Exception as e:
        print(f"\nFATAL: {e}")
        traceback.print_exc()
        sys.exit(1)

    personas = PHASE1_PERSONAS
    is_dry_run = args.no_llm

    # -- 2. Baseline (Days 1-N) --
    print(f"\n[3/4] Running baseline ({args.base_days} days)...")
    if is_dry_run:
        print("  (dry-run mode)")

    base_config = SimulationConfig(
        condition="social_life",
        n_days=args.base_days,
        rounds_per_day=args.rounds_per_day,
        verbose=not is_dry_run,
    )

    try:
        base_result = run_simulation(
            model=model, embedder=embedder,
            personas=personas, goods=FULL_CATALOG,
            config=base_config,
        )
    except Exception as e:
        print(f"\nERROR during baseline: {e}")
        traceback.print_exc()
        sys.exit(1)

    print(f"  Baseline complete. Final agents: {len(base_result.final_agents)}")

    # -- 3. Intervention (Days N+1 to N+M) --
    print(f"\n[4/4] Running {args.subculture} intervention ({args.intervention_days} days)...")

    int_config = InterventionConfig(
        subculture=args.subculture,
        intervention_days=args.intervention_days,
        rounds_per_day=args.rounds_per_day,
        verbose=not is_dry_run,
    )

    try:
        int_result = run_intervention(
            model=model, embedder=embedder,
            base_agents=base_result.final_agents,
            personas=personas,
            config=int_config,
        )
    except Exception as e:
        print(f"\nERROR during intervention: {e}")
        traceback.print_exc()
        sys.exit(1)

    # -- Results --
    print()
    print("=" * 60)
    print("  Intervention Results")
    print("=" * 60)
    print(f"  Influencer:    {int_result.influencer_name}")
    print(f"  Subculture:    {int_result.subculture}")
    print(f"  Days run:      {len(int_result.daily_results)}")

    total_trades = sum(len(dr.trade_history) for dr in int_result.daily_results)
    print(f"  Total trades:  {total_trades}")

    if int_result.final_agents:
        consumers = [a for a in int_result.final_agents if a.role == "consumer"]
        print(f"\n  Final consumer states ({len(consumers)}):")
        for a in consumers[:5]:
            inv = ", ".join(f"{k}: {v}" for k, v in a.inventory.items() if v > 0) or "(empty)"
            print(f"    {a.name:25s} cash=${a.cash:>10.2f}  [{inv}]")
        if len(consumers) > 5:
            print(f"    ... and {len(consumers) - 5} more")

    print()
    print("=" * 60)
    print("Phase 5a complete.")


if __name__ == "__main__":
    main()
