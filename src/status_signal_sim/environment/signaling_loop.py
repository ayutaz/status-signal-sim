"""Simulation loop for non-monetary signaling experiments (Phase 5b).

Replaces the marketplace trading loop with narrative decision scenarios.
Each day, agents face signaling scenarios and optionally participate in
date conversations (Social Life condition only).

Daily cycle:
1. Narrative scenarios (all 4 domains)
2. Daily events (3 per agent)
3. Date conversations (Social Life only)
4. Post-date reflections (Social Life only)
"""

from __future__ import annotations

import dataclasses
import random as _random
from collections.abc import Callable, Sequence

import numpy as np
from concordia.language_model.language_model import LanguageModel

from ..agents.builder import build_consumers, build_conversation_entities
from ..components.daily_events import apply_daily_events
from ..components.reflection import apply_reflection
from ..components.visual_observation import generate_mutual_premises
from ..config.narrative_scenarios import ALL_SCENARIOS, NarrativeScenario
from ..config.personas import Persona
from ..environment.conversation_session import run_conversation
from ..environment.date_pairing import generate_daily_pairs, split_by_gender
from ..environment.narrative_engine import NarrativeResult, run_daily_scenarios

Embedder = Callable[[str], np.ndarray]


@dataclasses.dataclass
class SignalingConfig:
    """Configuration for non-monetary signaling experiments."""

    condition: str = "social_life"
    """'social_life' or 'no_social_life'."""

    n_days: int = 5
    """Number of simulation days."""

    domains: list[str] | None = None
    """Which scenario domains to include (default: all 4)."""

    verbose: bool = False


@dataclasses.dataclass
class SignalingResult:
    """Result of a non-monetary signaling experiment."""

    narrative_result: NarrativeResult
    """All scenario choices across all days."""

    config: SignalingConfig

    culture: str
    """Cultural group identifier ('la' or 'kerala')."""


def run_signaling_experiment(
    model: LanguageModel,
    embedder: Embedder,
    personas: Sequence[Persona],
    config: SignalingConfig,
    culture: str = "la",
) -> SignalingResult:
    """Run a non-monetary signaling experiment.

    Args:
        model: Language model for agent cognition.
        embedder: Sentence-embedding function.
        personas: Consumer persona definitions.
        config: Experiment configuration.
        culture: Cultural group label ('la' or 'kerala').

    Returns:
        SignalingResult with all choices.
    """
    # -- Build entities --
    consumer_entities, consumer_banks, _ = build_consumers(
        model, embedder, personas,
    )

    # Build conversation entities for social condition
    conversation_entities = None
    if config.condition == "social_life":
        conversation_entities = build_conversation_entities(
            model, consumer_banks, personas,
        )

    # Select scenarios
    if config.domains:
        scenarios = [ALL_SCENARIOS[d] for d in config.domains if d in ALL_SCENARIOS]
    else:
        scenarios = list(ALL_SCENARIOS.values())

    is_social = config.condition == "social_life"
    all_choices = []
    past_pairs: set[tuple[str, str]] = set()

    for day in range(1, config.n_days + 1):
        if config.verbose:
            print(f"\n{'='*60}")
            print(f"  Day {day}/{config.n_days}  ({config.condition}, {culture})")
            print(f"{'='*60}")

        # 1. Narrative scenarios
        day_choices = run_daily_scenarios(
            entities=consumer_entities,
            scenarios=scenarios,
            day=day,
            social_condition=is_social,
        )
        all_choices.extend(day_choices)

        if config.verbose:
            print(f"  Choices recorded: {len(day_choices)}")

        # 2. Daily events
        apply_daily_events(
            model=model,
            entities=consumer_entities,
            day=day,
            n_events=3,
        )

        # 3. Date conversations (Social Life only)
        if is_social and conversation_entities is not None:
            _run_signaling_dates(
                model=model,
                embedder=embedder,
                conversation_entities=conversation_entities,
                personas=personas,
                day=day,
                past_pairs=past_pairs,
                verbose=config.verbose,
            )

    return SignalingResult(
        narrative_result=NarrativeResult(choices=all_choices),
        config=config,
        culture=culture,
    )


def _run_signaling_dates(
    *,
    model: LanguageModel,
    embedder: Embedder,
    conversation_entities: list,
    personas: Sequence[Persona],
    day: int,
    past_pairs: set[tuple[str, str]],
    verbose: bool = False,
) -> None:
    """Run date conversations for non-monetary signaling experiment."""
    males, females = split_by_gender(personas)
    pairs = generate_daily_pairs(males, females, day, past_pairs, _random.Random(day))

    if verbose and pairs:
        print(f"  Date pairings: {len(pairs)} pair(s)")

    convo_by_name = {e.name: e for e in conversation_entities}
    rng = _random.Random(day * 1000)

    for male_name, female_name in pairs:
        entity_a = convo_by_name.get(male_name)
        entity_b = convo_by_name.get(female_name)
        if entity_a is None or entity_b is None:
            continue

        # Simple premises (no marketplace inventory in non-monetary experiment)
        premise_a = (
            f"[Day {day}] {male_name} arrives at a café for a first date"
            f" with {female_name}."
        )
        premise_b = (
            f"[Day {day}] {female_name} arrives at a café for a first date"
            f" with {male_name}."
        )

        run_conversation(
            model=model, embedder=embedder,
            entity_a=entity_a, entity_b=entity_b,
            premise_a=premise_a, premise_b=premise_b,
            verbose=verbose,
        )

        apply_reflection(model, entity_a, female_name, day)
        apply_reflection(model, entity_b, male_name, day)
