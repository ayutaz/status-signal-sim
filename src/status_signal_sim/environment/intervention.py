"""Influencer intervention experiment (Phase 5a).

Rehydrates Day 5 simulation state, injects influencer agents and
subculture items, then runs Days 6-10 to measure subculture formation.

Usage::

    result = run_intervention(
        model=model,
        embedder=embedder,
        base_result=phase4_result,
        personas=personas,
        subculture="hipster",
    )
"""

from __future__ import annotations

import copy
import dataclasses
import random as _random
from collections.abc import Callable, Sequence
from typing import Any

import numpy as np
from concordia.agents.entity_agent_with_logging import EntityAgentWithLogging
from concordia.contrib.components.game_master.marketplace import Good, MarketplaceAgent
from concordia.language_model.language_model import LanguageModel

from ..agents.builder import (
    build_consumers,
    build_conversation_entities,
    build_producer_entities,
)
from ..agents.influencer import build_influencer
from ..components.daily_events import apply_daily_events
from ..components.food_consumption import process_food_consumption
from ..components.reflection import apply_reflection
from ..components.visual_observation import generate_mutual_premises
from ..config.goods_catalog import FULL_CATALOG
from ..config.personas import Persona
from ..config.subculture_catalog import ALL_SUBCULTURE_GOODS
from ..environment.conversation_session import run_conversation
from ..environment.date_pairing import generate_daily_pairs, split_by_gender
from ..environment.market_session import MarketSessionResult, run_market_session

Embedder = Callable[[str], np.ndarray]


@dataclasses.dataclass
class InterventionConfig:
    """Parameters for the influencer intervention experiment."""

    subculture: str = "hipster"
    """Subculture condition: 'hipster' or 'streetwear'."""

    intervention_days: int = 5
    """Number of additional days to run (Days 6-10)."""

    rounds_per_day: int = 5
    """Trading rounds per day."""

    verbose: bool = False


@dataclasses.dataclass
class InterventionResult:
    """Result of an influencer intervention experiment."""

    daily_results: list[MarketSessionResult]
    """Market results for Days 6-10."""

    final_agents: list[MarketplaceAgent]
    """Final agent states after Day 10."""

    config: InterventionConfig

    influencer_name: str
    """Name of the influencer agent."""

    subculture: str
    """Which subculture was promoted."""


def run_intervention(
    model: LanguageModel,
    embedder: Embedder,
    base_agents: list[MarketplaceAgent],
    personas: Sequence[Persona],
    config: InterventionConfig | None = None,
) -> InterventionResult:
    """Run the influencer intervention experiment.

    Rebuilds agents from the base marketplace agent states (cash/inventory
    from Day 5), adds subculture goods and an influencer agent, then runs
    additional days.

    Args:
        model: Language model for cognition.
        embedder: Sentence-embedding function.
        base_agents: MarketplaceAgent states from Day 5 (from Phase 4).
        personas: Consumer persona definitions (for rebuilding entities).
        config: Intervention parameters.

    Returns:
        InterventionResult with daily market results.
    """
    if config is None:
        config = InterventionConfig()

    # -- 1. Rebuild consumer entities from saved state ----------------------
    consumer_entities, consumer_banks, consumer_mp_agents = build_consumers(
        model, embedder, personas,
    )

    # Restore cash and inventory from base_agents
    base_by_name = {a.name: a for a in base_agents if a.role == "consumer"}
    for mp_agent in consumer_mp_agents:
        base = base_by_name.get(mp_agent.name)
        if base is not None:
            mp_agent.cash = base.cash
            mp_agent.inventory = copy.deepcopy(base.inventory)

    # Build conversation entities (share memory banks)
    conversation_entities = build_conversation_entities(
        model, consumer_banks, personas,
    )

    # -- 2. Build producers for expanded catalog ----------------------------
    expanded_goods = list(FULL_CATALOG) + list(ALL_SUBCULTURE_GOODS)
    producer_entities, _prod_banks, producer_mp_agents = build_producer_entities(
        model, embedder, expanded_goods,
    )

    all_entities = consumer_entities + producer_entities
    marketplace_agents = consumer_mp_agents + producer_mp_agents

    # -- 3. Build influencer agent ------------------------------------------
    influencer_entity, _inf_bank, influencer_persona = build_influencer(
        model, embedder, config.subculture,
    )

    # -- 4. Run Days 6-10 ---------------------------------------------------
    daily_results: list[MarketSessionResult] = []
    past_pairs: set[tuple[str, str]] = set()

    for day in range(6, 6 + config.intervention_days):
        if config.verbose:
            print(f"\n{'='*60}")
            print(f"  Day {day} ({config.subculture} intervention)")
            print(f"{'='*60}")

        # 4a. Market session
        result = run_market_session(
            model=model,
            entities=all_entities,
            marketplace_agents=marketplace_agents,
            goods=expanded_goods,
            n_rounds=config.rounds_per_day,
            market_type="clearing_house",
            embedder=embedder,
            verbose=config.verbose,
            replenish_producers=True,
        )
        daily_results.append(result)
        marketplace_agents = result.agents

        # 4b. Daily events
        apply_daily_events(
            model=model,
            entities=consumer_entities,
            day=day,
            n_events=3,
        )

        # 4c. Food consumption
        process_food_consumption(
            entities=consumer_entities,
            marketplace_agents=marketplace_agents,
            day=day,
        )

        # 4d. Date conversations (with influencer injected)
        _run_intervention_dates(
            model=model,
            embedder=embedder,
            conversation_entities=conversation_entities,
            influencer_entity=influencer_entity,
            influencer_persona=influencer_persona,
            consumer_mp_agents=[a for a in marketplace_agents if a.role == "consumer"],
            personas=personas,
            day=day,
            past_pairs=past_pairs,
            verbose=config.verbose,
        )

    return InterventionResult(
        daily_results=daily_results,
        final_agents=marketplace_agents,
        config=config,
        influencer_name=influencer_persona.name,
        subculture=config.subculture,
    )


def _run_intervention_dates(
    *,
    model: LanguageModel,
    embedder: Embedder,
    conversation_entities: list[EntityAgentWithLogging],
    influencer_entity: EntityAgentWithLogging,
    influencer_persona: Persona,
    consumer_mp_agents: list[MarketplaceAgent],
    personas: Sequence[Persona],
    day: int,
    past_pairs: set[tuple[str, str]],
    verbose: bool = False,
) -> None:
    """Run date conversations with influencer participation.

    Some agents are paired with the influencer instead of each other.
    The influencer replaces one partner per pair for a subset of dates.
    """
    males, females = split_by_gender(personas)
    pairs = generate_daily_pairs(males, females, day, past_pairs, _random.Random(day))

    if verbose and pairs:
        print(f"\n  Date pairings for day {day}: {len(pairs)} pair(s) + influencer")

    convo_by_name = {e.name: e for e in conversation_entities}
    mp_by_name = {a.name: a for a in consumer_mp_agents}

    rng = _random.Random(day * 1000)

    # First pair gets the influencer as partner instead
    for i, (male_name, female_name) in enumerate(pairs):
        entity_a = convo_by_name.get(male_name)
        entity_b = convo_by_name.get(female_name)
        mp_a = mp_by_name.get(male_name)
        mp_b = mp_by_name.get(female_name)

        if entity_a is None or entity_b is None:
            continue
        if mp_a is None or mp_b is None:
            continue

        # Every other pair, substitute one partner with the influencer
        if i % 2 == 0:
            # Male dates influencer
            inf_mp = MarketplaceAgent(
                name=influencer_persona.name, role="consumer",
                cash=0, inventory={}, queue=[],
            )
            premise_a, premise_inf = generate_mutual_premises(
                model, male_name, influencer_persona.name,
                mp_a, inf_mp, day, rng,
            )
            if verbose:
                print(f"    {male_name} <-> {influencer_persona.name} (influencer)")
            run_conversation(
                model=model, embedder=embedder,
                entity_a=entity_a, entity_b=influencer_entity,
                premise_a=premise_a, premise_b=premise_inf,
                verbose=verbose,
            )
            apply_reflection(model, entity_a, influencer_persona.name, day)
        else:
            # Regular pair
            premise_a, premise_b = generate_mutual_premises(
                model, male_name, female_name, mp_a, mp_b, day, rng,
            )
            if verbose:
                print(f"    {male_name} <-> {female_name}")
            run_conversation(
                model=model, embedder=embedder,
                entity_a=entity_a, entity_b=entity_b,
                premise_a=premise_a, premise_b=premise_b,
                verbose=verbose,
            )
            apply_reflection(model, entity_a, female_name, day)
            apply_reflection(model, entity_b, male_name, day)
