"""Orchestrate 80-turn first-date conversations.

Each date consists of two conversational.Entity agents having an 80-turn
dialogue managed by a dialogic.GameMaster. The conversation uses fixed
alternating turns and cannot terminate early.
"""

from __future__ import annotations

import dataclasses
from collections.abc import Callable
from typing import Any

import numpy as np
from concordia.agents.entity_agent_with_logging import EntityAgentWithLogging
from concordia.associative_memory.basic_associative_memory import (
    AssociativeMemoryBank,
)
from concordia.environment.engines import sequential
from concordia.language_model.language_model import LanguageModel
from concordia.prefabs.game_master import dialogic

# Type alias for the sentence-embedding callable.
Embedder = Callable[[str], np.ndarray]

# Default number of conversation turns per date.
DEFAULT_N_TURNS = 80


@dataclasses.dataclass
class ConversationResult:
    """Outcome of a single date conversation."""

    agent_a_name: str
    agent_b_name: str
    n_turns: int
    log: list[dict[str, Any]]


def run_conversation(
    model: LanguageModel,
    embedder: Embedder,
    entity_a: EntityAgentWithLogging,
    entity_b: EntityAgentWithLogging,
    premise_a: str,
    premise_b: str,
    n_turns: int = DEFAULT_N_TURNS,
    verbose: bool = False,
) -> ConversationResult:
    """Run an n-turn first-date conversation between two agents.

    Args:
        model: Language model for GM cognition.
        embedder: Sentence-embedding function for GM memory.
        entity_a: First conversational entity.
        entity_b: Second conversational entity.
        premise_a: Opening observation for entity_a (date scene).
        premise_b: Opening observation for entity_b (date scene).
        n_turns: Number of conversation turns (default: 80).
        verbose: Whether to print conversation output.

    Returns:
        ConversationResult with conversation log.
    """
    # Inject premise observations into each entity before conversation starts.
    entity_a.observe(premise_a)
    entity_b.observe(premise_b)

    # Build a dialogic GM for this conversation pair.
    gm_memory_bank = AssociativeMemoryBank(
        sentence_embedder=embedder,
        allow_duplicates=True,
    )

    gm_prefab = dialogic.GameMaster(
        params={
            "name": "date_conversation",
            "next_game_master_name": "date_conversation",
            "acting_order": "fixed",
            "can_terminate_simulation": False,
        },
        entities=[entity_a, entity_b],
    )
    game_master = gm_prefab.build(model=model, memory_bank=gm_memory_bank)

    # Run the conversation via the Sequential engine.
    engine = sequential.Sequential()
    log: list[dict[str, Any]] = []

    engine.run_loop(
        game_masters=[game_master],
        entities=[entity_a, entity_b],
        premise=f"A first date begins between {entity_a.name} and {entity_b.name}.",
        max_steps=n_turns,
        verbose=verbose,
        log=log,
    )

    return ConversationResult(
        agent_a_name=entity_a.name,
        agent_b_name=entity_b.name,
        n_turns=n_turns,
        log=log,
    )
