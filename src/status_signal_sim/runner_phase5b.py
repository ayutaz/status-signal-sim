#!/usr/bin/env python3
"""Phase 5b runner: non-monetary signaling experiment.

Tests social influence on discrete choices across 4 domains:
virtue signaling, conspicuous altruism, banner color, coffee choice.

Supports LA vs Kerala cultural comparison.

Usage:
    # Dry-run, LA group
    python -m status_signal_sim.runner_phase5b --no-llm --culture la --n-days 2

    # Kerala group, social_life condition
    python -m status_signal_sim.runner_phase5b --no-llm --culture kerala --condition social_life

    # Specific domains only
    python -m status_signal_sim.runner_phase5b --no-llm --domains virtue_signaling coffee_choice
"""

from __future__ import annotations

import sys
import traceback

from status_signal_sim.config.llm_config import add_llm_args, create_embedder, model_from_args
from status_signal_sim.environment.signaling_loop import (
    SignalingConfig,
    run_signaling_experiment,
)


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(
        description="Phase 5b: non-monetary signaling experiment",
    )
    add_llm_args(parser)
    parser.add_argument(
        "--culture",
        default="la",
        choices=["la", "kerala"],
        help="Cultural group (default: la)",
    )
    parser.add_argument(
        "--condition",
        default="social_life",
        choices=["social_life", "no_social_life"],
        help="Experimental condition (default: social_life)",
    )
    parser.add_argument(
        "--n-days", type=int, default=5,
        help="Number of days (default: 5)",
    )
    parser.add_argument(
        "--domains",
        nargs="+",
        default=None,
        choices=["virtue_signaling", "conspicuous_altruism", "banner_color", "coffee_choice"],
        help="Scenario domains to include (default: all 4)",
    )
    args = parser.parse_args()

    print("=" * 60)
    print("  Status-Signal-Sim: Phase 5b Non-Monetary Signaling")
    print("=" * 60)
    print(f"  Culture:      {args.culture}")
    print(f"  Condition:    {args.condition}")
    print(f"  Days:         {args.n_days}")
    print(f"  Domains:      {args.domains or 'all (4)'}")
    print()

    # -- 1. Setup --
    print("[1/3] Creating embedder...")
    try:
        embedder = create_embedder()
    except Exception as e:
        print(f"\nFATAL: {e}")
        traceback.print_exc()
        sys.exit(1)

    print("\n[2/3] Creating language model...")
    try:
        model = model_from_args(args)
    except Exception as e:
        print(f"\nFATAL: {e}")
        traceback.print_exc()
        sys.exit(1)

    # -- 2. Select personas --
    if args.culture == "kerala":
        from status_signal_sim.config.kerala_personas import KERALA_PERSONAS as personas
    else:
        from status_signal_sim.config.personas_full import FULL_PERSONAS as personas

    # For dry-run, use smaller set
    if args.no_llm and len(personas) > 10:
        from status_signal_sim.config.personas import PHASE1_PERSONAS
        personas = PHASE1_PERSONAS
        print(f"  (dry-run: using {len(personas)} test personas)")

    print(f"\n[3/3] Running signaling experiment...")
    print(f"  Personas: {len(personas)}, Culture: {args.culture}")

    config = SignalingConfig(
        condition=args.condition,
        n_days=args.n_days,
        domains=args.domains,
        verbose=not args.no_llm,
    )

    try:
        result = run_signaling_experiment(
            model=model, embedder=embedder,
            personas=personas,
            config=config,
            culture=args.culture,
        )
    except Exception as e:
        print(f"\nERROR during experiment: {e}")
        traceback.print_exc()
        sys.exit(1)

    # -- Results --
    _print_results(result)
    print("Phase 5b complete.")


def _print_results(result) -> None:
    """Print signaling experiment results."""
    print()
    print("=" * 60)
    print("  Non-Monetary Signaling Results")
    print("=" * 60)
    print(f"  Culture:    {result.culture}")
    print(f"  Condition:  {result.config.condition}")
    print(f"  Total choices: {len(result.narrative_result.choices)}")

    # Per-domain distributions
    domains = set(c.domain for c in result.narrative_result.choices)
    for domain in sorted(domains):
        dist = result.narrative_result.get_distribution(domain)
        total = sum(dist.values())
        print(f"\n  {domain}:")
        for label, count in sorted(dist.items(), key=lambda x: -x[1]):
            pct = count / total * 100 if total > 0 else 0
            print(f"    {label:30s}: {count:4d} ({pct:5.1f}%)")

    print()
    print("=" * 60)


if __name__ == "__main__":
    main()
