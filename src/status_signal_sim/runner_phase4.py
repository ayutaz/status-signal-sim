#!/usr/bin/env python3
"""Phase 4 runner: full-scale batch simulation and analysis.

Usage:
    # Dry-run with 1 seed per condition, 1 day
    python -m status_signal_sim.runner_phase4 --no-llm --n-seeds 1 --n-days 1

    # Full run: 3 conditions x 10 seeds x 5 days
    python -m status_signal_sim.runner_phase4

    # Custom: 2 seeds, specific condition
    python -m status_signal_sim.runner_phase4 --n-seeds 2 --conditions social_life no_social_life
"""

from __future__ import annotations

import sys
import traceback

from status_signal_sim.analysis.pipeline import run_analysis_pipeline
from status_signal_sim.config.experiment_conditions import generate_experiment_specs
from status_signal_sim.config.llm_config import add_llm_args, create_embedder, model_from_args
from status_signal_sim.environment.batch_runner import run_batch


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(
        description="Phase 4: full-scale batch simulation and analysis",
    )
    add_llm_args(parser)
    parser.add_argument(
        "--conditions",
        nargs="+",
        default=None,
        choices=["social_life", "no_social_life", "fixed_price"],
        help="Conditions to run (default: all three)",
    )
    parser.add_argument(
        "--n-seeds", type=int, default=10,
        help="Number of seeds per condition (default: 10)",
    )
    parser.add_argument(
        "--n-days", type=int, default=5,
        help="Number of days per simulation (default: 5)",
    )
    parser.add_argument(
        "--rounds-per-day", type=int, default=5,
        help="Rounds per day (default: 5)",
    )
    parser.add_argument(
        "--output-dir", default="results",
        help="Output directory for results (default: results/)",
    )
    parser.add_argument(
        "--skip-analysis", action="store_true",
        help="Skip the analysis pipeline (only run simulations)",
    )
    args = parser.parse_args()

    specs = generate_experiment_specs(
        conditions=args.conditions,
        n_seeds=args.n_seeds,
        n_days=args.n_days,
        rounds_per_day=args.rounds_per_day,
    )

    print("=" * 60)
    print("  Status-Signal-Sim: Phase 4 Full-Scale Simulation")
    print("=" * 60)
    print(f"  Conditions:   {args.conditions or 'all (3)'}")
    print(f"  Seeds:        {args.n_seeds}")
    print(f"  Days:         {args.n_days}")
    print(f"  Rounds/day:   {args.rounds_per_day}")
    print(f"  Total runs:   {len(specs)}")
    print(f"  Output:       {args.output_dir}")
    print()

    # -- 1. Embedder --
    print("[1/4] Creating embedder...")
    try:
        embedder = create_embedder()
    except Exception as e:
        print(f"\nFATAL: {e}")
        traceback.print_exc()
        sys.exit(1)

    # -- 2. LLM --
    print("\n[2/4] Creating language model...")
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

    # -- 3. Batch simulation --
    print(f"\n[3/4] Running {len(specs)} simulation(s)...")
    if args.no_llm:
        print("  (dry-run: agents produce empty/default responses)")

    try:
        batch_result = run_batch(
            model=model,
            embedder=embedder,
            specs=specs,
            verbose=False,
            output_dir=args.output_dir + "/data",
        )
    except Exception as e:
        print(f"\nERROR during batch simulation: {e}")
        traceback.print_exc()
        sys.exit(1)

    print(f"\n  Completed: {len(batch_result.runs)}/{len(specs)} runs")

    # -- 4. Analysis --
    if not args.skip_analysis and batch_result.runs:
        print(f"\n[4/4] Running analysis pipeline...")
        try:
            report = run_analysis_pipeline(batch_result, output_dir=args.output_dir)
            _print_summary(report)
        except Exception as e:
            print(f"\nERROR during analysis: {e}")
            traceback.print_exc()
    else:
        print("\n[4/4] Skipping analysis.")

    print("\nPhase 4 complete.")


def _print_summary(report: dict) -> None:
    """Print a human-readable summary of the analysis report."""
    print()
    print("=" * 60)
    print("  Analysis Summary")
    print("=" * 60)

    # Status ratios
    if "status_ratios" in report:
        print("\n  Status Purchase Ratios:")
        for cond, data in report["status_ratios"].items():
            print(f"    {cond:20s}: {data['mean_purchase']:.1%} (±{data.get('sem_purchase', 0):.1%})")

    # Statistical comparisons
    if "comparisons" in report:
        print("\n  Statistical Comparisons:")
        for comp in report["comparisons"]:
            print(f"    {comp['metric']:25s} {comp['groups']:35s} "
                  f"p={comp['p_corrected']:.4f} {comp['significance']}")

    # PED
    if "ped" in report:
        print("\n  PED Estimates:")
        for key, data in report["ped"].items():
            beta = data["mean_beta"]
            sem = data["sem_beta"]
            label = "Veblen" if beta > 0 else "Normal"
            if beta != beta:  # NaN check
                print(f"    {key:40s}: insufficient data")
            else:
                print(f"    {key:40s}: β={beta:+.2f} (±{sem:.2f}) [{label}]")

    print()
    print("=" * 60)


if __name__ == "__main__":
    main()
