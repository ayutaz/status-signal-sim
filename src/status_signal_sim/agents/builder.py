"""Build Concordia Entity agents and MarketplaceAgents from persona configs."""

from __future__ import annotations

from collections.abc import Callable, Sequence

import numpy as np
from concordia.agents.entity_agent_with_logging import EntityAgentWithLogging
from concordia.associative_memory.basic_associative_memory import (
    AssociativeMemoryBank,
)
from concordia.contrib.components.game_master.marketplace import (
    Good,
    MarketplaceAgent,
)
from concordia.language_model.language_model import LanguageModel
from concordia.prefabs.entity.basic import Entity
from concordia.prefabs.entity.conversational import Entity as ConversationalEntity

from ..config.personas import Persona

# Type alias for the sentence-embedding callable used by AssociativeMemoryBank.
Embedder = Callable[[str], np.ndarray]


# ---------------------------------------------------------------------------
# Consumer helpers
# ---------------------------------------------------------------------------

def build_consumer(
    model: LanguageModel,
    embedder: Embedder,
    persona: Persona,
) -> tuple[EntityAgentWithLogging, AssociativeMemoryBank, MarketplaceAgent]:
    """Create a single consumer entity from a persona config.

    Args:
        model: The language model used for cognition.
        embedder: A sentence-embedding function for the memory bank.
        persona: The persona configuration describing this consumer.

    Returns:
        A tuple of (entity_agent, memory_bank, marketplace_agent).
    """
    # 1. Memory bank
    memory_bank = AssociativeMemoryBank(sentence_embedder=embedder)
    memory_bank.add(persona.backstory)

    # 2. Entity (three-key-question actor)
    prefab = Entity(
        params={
            "name": persona.name,
            "goal": persona.goal,
        },
    )
    entity_agent = prefab.build(model=model, memory_bank=memory_bank)

    # 3. Marketplace agent
    marketplace_agent = MarketplaceAgent(
        name=persona.name,
        role="consumer",
        cash=persona.initial_cash,
        inventory={},
        queue=[],
    )

    return entity_agent, memory_bank, marketplace_agent


def build_consumers(
    model: LanguageModel,
    embedder: Embedder,
    personas: Sequence[Persona],
) -> tuple[list[EntityAgentWithLogging], list[AssociativeMemoryBank], list[MarketplaceAgent]]:
    """Build consumer entities for every persona in the sequence.

    Returns:
        Three parallel lists: (entity_agents, memory_banks, marketplace_agents).
    """
    agents: list[EntityAgentWithLogging] = []
    banks: list[AssociativeMemoryBank] = []
    market_agents: list[MarketplaceAgent] = []

    for persona in personas:
        entity, bank, mkt = build_consumer(model, embedder, persona)
        agents.append(entity)
        banks.append(bank)
        market_agents.append(mkt)

    return agents, banks, market_agents


# ---------------------------------------------------------------------------
# Producer helpers
# ---------------------------------------------------------------------------

def build_producer(good: Good) -> MarketplaceAgent:
    """Create an automated producer MarketplaceAgent for a single good.

    Producers are driven entirely by the MarketPlace component and do not
    need a full Entity agent.

    Args:
        good: The Good this producer sells.

    Returns:
        A MarketplaceAgent with role="producer".
    """
    return MarketplaceAgent(
        name=f"Seller_{good.id}",
        role="producer",
        cash=0.0,
        inventory={good.id: good.inventory} if good.inventory else {},
        queue=[],
    )


def build_producers(goods: Sequence[Good]) -> list[MarketplaceAgent]:
    """Create producer MarketplaceAgents for all goods (no Entity needed).

    Args:
        goods: The sequence of goods in the catalog.

    Returns:
        A list of MarketplaceAgent instances, one per good.
    """
    return [build_producer(g) for g in goods]


# ---------------------------------------------------------------------------
# Producer Entity helpers (producers need EntityAgents to respond to ask prompts)
# ---------------------------------------------------------------------------

def build_producer_entity(
    model: LanguageModel,
    embedder: Embedder,
    good: Good,
) -> tuple[EntityAgentWithLogging, AssociativeMemoryBank, MarketplaceAgent]:
    """Create a producer entity with EntityAgent for a single good.

    Unlike :func:`build_producer`, this also creates an ``EntityAgent`` so
    the producer can respond to the MarketPlace's ask-order prompt via LLM.
    """
    memory_bank = AssociativeMemoryBank(sentence_embedder=embedder)
    memory_bank.add(
        f"I am a seller of {good.id}. "
        f"I have {good.inventory} units in stock "
        f"at a base price of ${good.price}."
    )

    prefab = Entity(
        params={
            "name": f"Seller_{good.id}",
            "goal": f"Sell {good.id} at a competitive price to maximize revenue.",
        },
    )
    entity_agent = prefab.build(model=model, memory_bank=memory_bank)

    marketplace_agent = MarketplaceAgent(
        name=f"Seller_{good.id}",
        role="producer",
        cash=0.0,
        inventory={good.id: good.inventory} if good.inventory else {},
        queue=[],
    )

    return entity_agent, memory_bank, marketplace_agent


def build_producer_entities(
    model: LanguageModel,
    embedder: Embedder,
    goods: Sequence[Good],
) -> tuple[list[EntityAgentWithLogging], list[AssociativeMemoryBank], list[MarketplaceAgent]]:
    """Build producer EntityAgents and MarketplaceAgents for all goods."""
    entities: list[EntityAgentWithLogging] = []
    banks: list[AssociativeMemoryBank] = []
    market_agents: list[MarketplaceAgent] = []

    for good in goods:
        entity, bank, mkt = build_producer_entity(model, embedder, good)
        entities.append(entity)
        banks.append(bank)
        market_agents.append(mkt)

    return entities, banks, market_agents


# ---------------------------------------------------------------------------
# Conversation Entity helpers (Phase 3: social interaction / date conversations)
# ---------------------------------------------------------------------------

def build_conversation_entity(
    model: LanguageModel,
    memory_bank: AssociativeMemoryBank,
    persona: Persona,
) -> EntityAgentWithLogging:
    """Create a conversational entity for date conversations.

    This entity shares the same memory bank as the consumer's market entity,
    enabling the dual-entity strategy where market experiences inform
    conversations and vice versa.

    Args:
        model: The language model used for cognition.
        memory_bank: The EXISTING memory bank (shared with market entity).
        persona: The persona configuration.

    Returns:
        A conversational EntityAgentWithLogging.
    """
    prefab = ConversationalEntity(
        params={
            "name": persona.name,
        },
    )
    return prefab.build(model=model, memory_bank=memory_bank)


def build_conversation_entities(
    model: LanguageModel,
    memory_banks: Sequence[AssociativeMemoryBank],
    personas: Sequence[Persona],
) -> list[EntityAgentWithLogging]:
    """Build conversational entities for all personas.

    Each conversation entity shares its memory bank with the corresponding
    market entity, implementing the dual-entity strategy.

    Args:
        model: The language model used for cognition.
        memory_banks: Existing memory banks from build_consumers().
        personas: Persona configurations (same order as memory_banks).

    Returns:
        List of conversational EntityAgentWithLogging instances.
    """
    return [
        build_conversation_entity(model, bank, persona)
        for bank, persona in zip(memory_banks, personas)
    ]
