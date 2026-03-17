#!/usr/bin/env python3
"""Phase 1 runner: 5 consumers + 3 producers, Accessories only, 5 rounds.

Usage:
    # Dry-run (no LLM required)
    python -m status_signal_sim.runner_phase1 --no-llm

    # Ollama (default: gemma3:27b)
    python -m status_signal_sim.runner_phase1

    # Custom model / provider
    python -m status_signal_sim.runner_phase1 --api-type openai --model gpt-4o-mini
"""

from __future__ import annotations

import argparse
import sys
import traceback

from status_signal_sim.agents.builder import (
    build_consumers,
    build_producer_entities,
)
from status_signal_sim.config.goods_catalog import PHASE1_GOODS
from status_signal_sim.config.llm_config import (
    add_llm_args,
    create_embedder,
    model_from_args,
)
from status_signal_sim.config.personas import PHASE1_PERSONAS
from status_signal_sim.environment.market_session import (
    MarketSessionResult,
    run_market_session,
)


def print_results(result: MarketSessionResult) -> None:
    """Print a human-readable summary of the market session."""
    print()
    print("=" * 60)
    print("  Phase 1 Results Summary")
    print("=" * 60)

    # Trades executed
    executed = [t for t in result.trade_history if t.get("transaction_occurred")]
    print(f"\n  Trades executed: {len(executed)} / {len(result.trade_history)} orders")

    if executed:
        print("\n  Trade log:")
        for t in executed:
            print(
                f"    Round {t.get('round', '?')}: "
                f"{t.get('agent', '?')} {t.get('side', '?')} "
                f"{t.get('transaction_qty', 0)}x {t.get('good', '?')} "
                f"@ ${t.get('transaction_price_avg', 0):.2f}"
            )

    # Price history
    if result.price_history:
        print("\n  Price history by round:")
        for i, prices in enumerate(result.price_history):
            formatted = {
                k: f"${v:.2f}"
                for k, v in prices.items()
                if isinstance(v, (int, float)) and v == v  # skip NaN
            }
            print(f"    Round {i}: {formatted}")

    # Agent balances
    if result.agents:
        print("\n  Final agent balances:")
        for agent in result.agents:
            inv_str = (
                ", ".join(f"{k}: {v}" for k, v in agent.inventory.items() if v > 0)
                or "(empty)"
            )
            print(
                f"    {agent.name:25s}  cash=${agent.cash:>10.2f}  "
                f"inventory=[{inv_str}]"
            )

    print()
    print("=" * 60)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Phase 1: 5 consumers + 3 producers, Accessories, N rounds",
    )
    add_llm_args(parser)
    parser.add_argument(
        "--n-rounds", type=int, default=5, help="Number of rounds (default: 5)"
    )
    parser.add_argument(
        "--market-type",
        default="clearing_house",
        choices=["clearing_house", "fixed_prices"],
    )
    args = parser.parse_args()

    print("=" * 60)
    print("  Status-Signal-Sim: Phase 1 Marketplace")
    print("=" * 60)
    print()

    # -- 1. Embedder --
    print("[1/6] Creating embedder...")
    try:
        embedder = create_embedder()
    except Exception as e:
        print(f"\nFATAL: {e}")
        traceback.print_exc()
        sys.exit(1)

    # -- 2. LLM --
    print("\n[2/6] Creating language model...")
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

    # -- 3. Catalog & personas --
    goods = PHASE1_GOODS
    personas = PHASE1_PERSONAS
    print(f"\n[3/6] Goods: {[g.id for g in goods]}")
    print(f"       Personas: {[p.name for p in personas]}")

    # -- 4. Build consumer entities --
    print("\n[4/6] Building consumer agents...")
    consumer_entities, consumer_banks, consumer_mkt = build_consumers(
        model, embedder, personas
    )
    print(f"  {len(consumer_entities)} consumers built")

    # -- 5. Build producer entities --
    print("\n[5/6] Building producer agents...")
    producer_entities, producer_banks, producer_mkt = build_producer_entities(
        model, embedder, goods
    )
    print(f"  {len(producer_entities)} producers built")
    for p in producer_mkt:
        print(f"    {p.name}: inventory={p.inventory}")

    all_entities = consumer_entities + producer_entities
    all_mkt_agents = consumer_mkt + producer_mkt

    # -- 6. Run market session --
    print("\n[6/6] Running market session...")
    is_dry_run = args.no_llm
    if is_dry_run:
        print("  (dry-run: agents produce empty/default responses)")

    try:
        result = run_market_session(
            model=model,
            entities=all_entities,
            marketplace_agents=all_mkt_agents,
            goods=goods,
            n_rounds=args.n_rounds,
            market_type=args.market_type,
            embedder=embedder,
            verbose=not is_dry_run,
        )
    except Exception as e:
        print(f"\nERROR during market session: {e}")
        traceback.print_exc()
        sys.exit(1)

    print_results(result)
    print("Phase 1 complete.")


if __name__ == "__main__":
    main()
