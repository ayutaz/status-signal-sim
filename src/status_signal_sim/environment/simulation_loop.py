"""Multi-day simulation loop for Phase 2.

Orchestrates the day-by-day cycle of marketplace trading, daily events,
and food consumption across the three experimental conditions:

- **social_life**: 5 rounds/day x N days, with daily events and food.
- **fixed_price**: Same as social_life but with fixed market prices.
- **no_social_life**: All rounds in one continuous session, no events.

Usage
-----
>>> result = run_simulation(
...     model=my_llm,
...     embedder=my_embedder,
...     personas=PHASE1_PERSONAS,
...     goods=FULL_CATALOG,
...     config=SimulationConfig(condition="social_life", n_days=5),
... )
"""

from __future__ import annotations

import dataclasses
from collections.abc import Callable, Sequence

import numpy as np
from concordia.contrib.components.game_master.marketplace import Good, MarketplaceAgent
from concordia.language_model.language_model import LanguageModel

from ..agents.builder import build_consumers, build_producer_entities
from ..components.daily_events import apply_daily_events
from ..components.food_consumption import process_food_consumption
from ..config.personas import Persona
from ..environment.market_session import MarketSessionResult, run_market_session

# Type alias for the sentence-embedding callable.
Embedder = Callable[[str], np.ndarray]


# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

@dataclasses.dataclass
class SimulationConfig:
    """Parameters that define one experimental run."""

    condition: str = "social_life"
    """One of ``"social_life"``, ``"no_social_life"``, or ``"fixed_price"``."""

    n_days: int = 5
    """Number of simulated days."""

    rounds_per_day: int = 5
    """Trading rounds per day (social_life / fixed_price).

    For no_social_life the total rounds are ``n_days * rounds_per_day``
    executed in a single continuous session.
    """

    daily_events_per_agent: int = 3
    """Number of daily-event observations injected per agent each day."""

    verbose: bool = False
    """Whether to print step-by-step engine output."""

    def __post_init__(self) -> None:
        valid = {"social_life", "no_social_life", "fixed_price"}
        if self.condition not in valid:
            raise ValueError(
                f"condition must be one of {valid}, got {self.condition!r}"
            )


# ---------------------------------------------------------------------------
# Result
# ---------------------------------------------------------------------------

@dataclasses.dataclass
class SimulationResult:
    """Aggregated output of a full simulation run."""

    daily_results: list[MarketSessionResult]
    """Per-day (or single-session) market results."""

    final_agents: list[MarketplaceAgent]
    """Final marketplace-agent states (cash, inventory)."""

    config: SimulationConfig
    """The configuration that produced this result."""


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def run_simulation(
    model: LanguageModel,
    embedder: Embedder,
    personas: Sequence[Persona],
    goods: Sequence[Good],
    config: SimulationConfig,
) -> SimulationResult:
    """Run a complete multi-day simulation.

    Parameters
    ----------
    model:
        Language model for agent cognition and the game master.
    embedder:
        Sentence-embedding function for associative memory banks.
    personas:
        Consumer persona definitions.
    goods:
        Product catalog (``Good`` objects).
    config:
        Simulation parameters (condition, days, rounds, etc.).

    Returns
    -------
    SimulationResult
        Aggregated daily results and final agent states.
    """
    # -- Build entities (once; they persist across days) ---------------------
    consumer_entities, _consumer_banks, consumer_mp_agents = build_consumers(
        model, embedder, personas,
    )
    producer_entities, _producer_banks, producer_mp_agents = build_producer_entities(
        model, embedder, goods,
    )

    all_entities = consumer_entities + producer_entities
    marketplace_agents = consumer_mp_agents + producer_mp_agents

    # -- Dispatch by condition ----------------------------------------------
    if config.condition == "no_social_life":
        return _run_no_social_life(
            model=model,
            embedder=embedder,
            entities=all_entities,
            marketplace_agents=marketplace_agents,
            goods=goods,
            config=config,
        )

    return _run_daily_loop(
        model=model,
        embedder=embedder,
        entities=all_entities,
        marketplace_agents=marketplace_agents,
        consumer_entities=consumer_entities,
        goods=goods,
        config=config,
    )


# ---------------------------------------------------------------------------
# Internal: no-social-life (single continuous session)
# ---------------------------------------------------------------------------

def _run_no_social_life(
    *,
    model: LanguageModel,
    embedder: Embedder,
    entities,
    marketplace_agents: list[MarketplaceAgent],
    goods: Sequence[Good],
    config: SimulationConfig,
) -> SimulationResult:
    """Run all rounds in one shot with no daily events or food consumption."""
    total_rounds = config.n_days * config.rounds_per_day

    result = run_market_session(
        model=model,
        entities=entities,
        marketplace_agents=marketplace_agents,
        goods=goods,
        n_rounds=total_rounds,
        market_type="clearing_house",
        embedder=embedder,
        verbose=config.verbose,
    )

    return SimulationResult(
        daily_results=[result],
        final_agents=result.agents,
        config=config,
    )


# ---------------------------------------------------------------------------
# Internal: daily loop (social_life / fixed_price)
# ---------------------------------------------------------------------------

def _run_daily_loop(
    *,
    model: LanguageModel,
    embedder: Embedder,
    entities,
    marketplace_agents: list[MarketplaceAgent],
    consumer_entities,
    goods: Sequence[Good],
    config: SimulationConfig,
) -> SimulationResult:
    """Day-by-day loop with market sessions, daily events, and food."""
    market_type = (
        "fixed_prices" if config.condition == "fixed_price" else "clearing_house"
    )

    daily_results: list[MarketSessionResult] = []

    for day in range(1, config.n_days + 1):
        if config.verbose:
            print(f"\n{'='*60}")
            print(f"  Day {day}/{config.n_days}  ({config.condition})")
            print(f"{'='*60}")

        # 1. Run marketplace session for this day
        result = run_market_session(
            model=model,
            entities=entities,
            marketplace_agents=marketplace_agents,
            goods=goods,
            n_rounds=config.rounds_per_day,
            market_type=market_type,
            embedder=embedder,
            verbose=config.verbose,
            replenish_producers=True,
        )
        daily_results.append(result)

        # 2. Carry forward updated agent states for the next day
        marketplace_agents = result.agents

        # 3. Daily events (observations injected into consumer memories)
        apply_daily_events(
            model=model,
            entities=consumer_entities,
            day=day,
            n_events=config.daily_events_per_agent,
        )

        # 4. Food consumption
        process_food_consumption(
            entities=consumer_entities,
            marketplace_agents=marketplace_agents,
            day=day,
        )

        # 5. Day summary
        if config.verbose:
            _print_day_summary(day, result)

    return SimulationResult(
        daily_results=daily_results,
        final_agents=marketplace_agents,
        config=config,
    )


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _print_day_summary(day: int, result: MarketSessionResult) -> None:
    """Print a brief end-of-day summary to stdout."""
    n_trades = len(result.trade_history)
    consumer_agents = [a for a in result.agents if a.role == "consumer"]
    total_cash = sum(a.cash for a in consumer_agents)
    avg_cash = total_cash / len(consumer_agents) if consumer_agents else 0.0

    print(f"\n--- Day {day} summary ---")
    print(f"  Trades executed : {n_trades}")
    print(f"  Consumers       : {len(consumer_agents)}")
    print(f"  Avg consumer cash: ${avg_cash:,.2f}")
    if result.price_history:
        latest_prices = result.price_history[-1]
        for good_id, price in sorted(latest_prices.items()):
            print(f"  Last price {good_id}: ${price:,.2f}")
