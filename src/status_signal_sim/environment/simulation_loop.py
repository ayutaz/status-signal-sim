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

from ..agents.builder import build_consumers, build_conversation_entities, build_producer_entities
from ..components.daily_events import apply_daily_events
from ..components.food_consumption import process_food_consumption
from ..components.reflection import apply_reflection
from ..components.visual_observation import generate_mutual_premises
from ..config.personas import Persona
from ..environment.conversation_session import run_conversation
from ..environment.date_pairing import generate_daily_pairs, split_by_gender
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

    # -- Build conversation entities for social conditions (share memory banks)
    conversation_entities = None
    if config.condition in ("social_life", "fixed_price"):
        conversation_entities = build_conversation_entities(
            model, _consumer_banks, personas,
        )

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
        conversation_entities=conversation_entities,
        personas=personas,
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
    conversation_entities: list | None = None,
    personas: Sequence[Persona] | None = None,
) -> SimulationResult:
    """Day-by-day loop with market sessions, daily events, food, and dates."""
    market_type = (
        "fixed_prices" if config.condition == "fixed_price" else "clearing_house"
    )

    daily_results: list[MarketSessionResult] = []
    past_pairs: set[tuple[str, str]] = set()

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

        # 5. Social interaction (dates) — social_life and fixed_price only
        if conversation_entities is not None and personas is not None:
            _run_daily_dates(
                model=model,
                embedder=embedder,
                conversation_entities=conversation_entities,
                consumer_mp_agents=[a for a in marketplace_agents if a.role == "consumer"],
                personas=personas,
                day=day,
                past_pairs=past_pairs,
                verbose=config.verbose,
            )

        # 6. Day summary
        if config.verbose:
            _print_day_summary(day, result)

    return SimulationResult(
        daily_results=daily_results,
        final_agents=marketplace_agents,
        config=config,
    )


# ---------------------------------------------------------------------------
# Internal: daily date conversations
# ---------------------------------------------------------------------------

def _run_daily_dates(
    *,
    model: LanguageModel,
    embedder: Embedder,
    conversation_entities: list,
    consumer_mp_agents: list[MarketplaceAgent],
    personas: Sequence[Persona],
    day: int,
    past_pairs: set[tuple[str, str]],
    verbose: bool = False,
) -> None:
    """Run date conversations for one day."""
    import random as _random

    males, females = split_by_gender(personas)
    pairs = generate_daily_pairs(males, females, day, past_pairs, _random.Random(day))

    if verbose and pairs:
        print(f"\n  Date pairings for day {day}: {len(pairs)} pair(s)")

    # Build lookup: name -> conversation entity
    convo_by_name = {e.name: e for e in conversation_entities}
    # Build lookup: name -> marketplace agent
    mp_by_name = {a.name: a for a in consumer_mp_agents}

    rng = _random.Random(day * 1000)

    for male_name, female_name in pairs:
        entity_a = convo_by_name.get(male_name)
        entity_b = convo_by_name.get(female_name)
        mp_a = mp_by_name.get(male_name)
        mp_b = mp_by_name.get(female_name)

        if entity_a is None or entity_b is None:
            continue
        if mp_a is None or mp_b is None:
            continue

        # Generate date premises with visual observation
        premise_a, premise_b = generate_mutual_premises(
            model, male_name, female_name, mp_a, mp_b, day, rng,
        )

        if verbose:
            print(f"    {male_name} <-> {female_name}")

        # Run 80-turn conversation
        run_conversation(
            model=model,
            embedder=embedder,
            entity_a=entity_a,
            entity_b=entity_b,
            premise_a=premise_a,
            premise_b=premise_b,
            verbose=verbose,
        )

        # Post-date reflections
        apply_reflection(model, entity_a, female_name, day)
        apply_reflection(model, entity_b, male_name, day)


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
