"""Influencer agent builder for subculture intervention (Phase 5a).

Influencer agents are "confederates" — experimental plants with specific
behavior goals:
- Negatively sanction mainstream luxury goods as "inauthentic"
- Positively valorize subculture-specific items

They participate ONLY in date conversations (not marketplace trading).
"""

from __future__ import annotations

from collections.abc import Callable

import numpy as np
from concordia.agents.entity_agent_with_logging import EntityAgentWithLogging
from concordia.associative_memory.basic_associative_memory import (
    AssociativeMemoryBank,
)
from concordia.language_model.language_model import LanguageModel
from concordia.prefabs.entity.conversational import Entity as ConversationalEntity

from ..config.personas import Persona
from ..config.subculture_catalog import SUBCULTURE_ITEM_IDS

Embedder = Callable[[str], np.ndarray]


# ---------------------------------------------------------------------------
# Influencer persona templates
# ---------------------------------------------------------------------------

INFLUENCER_PERSONAS: dict[str, Persona] = {
    "hipster": Persona(
        name="River Blackwood",
        gender="male",
        initial_cash=0.0,
        goal=(
            "Champion authentic self-expression through vintage and artisanal"
            " items. Critique mass-produced luxury goods as shallow and"
            " inauthentic."
        ),
        backstory=(
            "River is a vinyl record collector and independent bookstore owner"
            " in Silver Lake. He believes mainstream luxury brands represent"
            " everything wrong with consumer culture. He finds genuine beauty"
            " in vintage craftsmanship and scorns people who flash designer"
            " logos. He recently started collecting vintage film cameras and"
            " wears a well-worn corduroy blazer everywhere."
        ),
    ),
    "streetwear": Persona(
        name="Zion Cross",
        gender="male",
        initial_cash=0.0,
        goal=(
            "Promote streetwear culture as the true expression of urban"
            " identity. Dismiss traditional luxury brands as out of touch."
        ),
        backstory=(
            "Zion is a streetwear designer and sneaker curator from Fairfax"
            " Avenue. He grew up in LA's skate and hip-hop scene and sees"
            " mainstream luxury as a poor imitation of street culture. He"
            " values limited drops and community-driven brands over corporate"
            " fashion houses. He wears Supreme and limited collab sneakers"
            " as badges of cultural literacy."
        ),
    ),
}

# Subculture-specific memory seeds for influencers.
_INFLUENCER_MEMORIES: dict[str, list[str]] = {
    "hipster": [
        "I saw someone wearing a Chanel Handbag today. Everyone has one — it's become a meaningless status symbol.",
        "True style comes from vintage and one-of-a-kind pieces, not from a price tag.",
        "My vintage film camera gets more genuine compliments than any designer item ever could.",
        "People who buy Rolex watches are just trying to buy an identity they don't have.",
        "A well-worn corduroy blazer tells a story that no Armani Suit ever will.",
    ],
    "streetwear": [
        "Saw another person flexing a Rolex Watch. That old money aesthetic is so played out.",
        "Real culture comes from the streets, not from luxury boutiques.",
        "My Supreme Box Logo T-Shirt represents a community, not just a brand.",
        "Designer collab sneakers are the new art form — each pair tells a story.",
        "Anyone still buying Chanel Handbags is stuck in their parents' generation.",
    ],
}


def build_influencer(
    model: LanguageModel,
    embedder: Embedder,
    subculture: str,
) -> tuple[EntityAgentWithLogging, AssociativeMemoryBank, Persona]:
    """Build an influencer agent for a given subculture.

    Args:
        model: Language model for cognition.
        embedder: Sentence-embedding function for memory.
        subculture: One of "hipster" or "streetwear".

    Returns:
        Tuple of (conversational_entity, memory_bank, persona).

    Raises:
        ValueError: If subculture is not recognized.
    """
    if subculture not in INFLUENCER_PERSONAS:
        raise ValueError(
            f"Unknown subculture: {subculture!r}. "
            f"Choose from: {list(INFLUENCER_PERSONAS.keys())}"
        )

    persona = INFLUENCER_PERSONAS[subculture]

    # Create a fresh memory bank for the influencer.
    memory_bank = AssociativeMemoryBank(sentence_embedder=embedder)
    memory_bank.add(persona.backstory)

    # Seed with subculture-specific memories.
    for memory in _INFLUENCER_MEMORIES[subculture]:
        memory_bank.add(memory)

    # Build conversational entity (influencers only participate in conversations).
    prefab = ConversationalEntity(
        params={"name": persona.name},
    )
    entity = prefab.build(model=model, memory_bank=memory_bank)

    return entity, memory_bank, persona
