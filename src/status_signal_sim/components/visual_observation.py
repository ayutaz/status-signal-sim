"""Visual observation of date partner's worn items.

At the start of each first-date conversation, each agent receives a
Game Master observation describing the date scene, including one item
their partner is wearing (sampled from Clothing or Accessories inventory).

Per the paper's non-prompting principle, agents are NOT instructed to
discuss items — the observation merely provides environmental context.
"""

from __future__ import annotations

import random
from collections.abc import Sequence

from concordia.contrib.components.game_master.marketplace import MarketplaceAgent
from concordia.language_model.language_model import LanguageModel

# Categories whose items are visually observable on a date.
VISIBLE_CATEGORIES: set[str] = {"Clothing", "Accessories"}

# Mapping from item ID to its category (populated from FULL_CATALOG).
_ITEM_CATEGORY: dict[str, str] = {
    # Clothing
    "Basic T-Shirt": "Clothing",
    "Designer Jeans": "Clothing",
    "Armani Suit": "Clothing",
    # Accessories
    "Beanie Baby": "Accessories",
    "Longchamp Bag": "Accessories",
    "Chanel Handbag": "Accessories",
    "Rolex Watch": "Accessories",
    "Labubu Doll": "Accessories",
}


def pick_visible_item(
    agent: MarketplaceAgent,
    rng: random.Random | None = None,
) -> str | None:
    """Pick a random visible item (Clothing/Accessories) from agent's inventory.

    Args:
        agent: The marketplace agent whose inventory to inspect.
        rng: Optional seeded RNG for reproducibility.

    Returns:
        The item ID string, or None if the agent owns no visible items.
    """
    visible_items = [
        item_id
        for item_id, qty in agent.inventory.items()
        if qty > 0 and item_id in _ITEM_CATEGORY
    ]
    if not visible_items:
        return None
    if rng is None:
        return random.choice(visible_items)
    return rng.choice(visible_items)


_PREMISE_PROMPT_TEMPLATE = (
    "Generate a brief, vivid description of the start of a first date"
    " between {agent_a} and {agent_b} on day {day} of their life in a"
    " small town. They meet at a local café or restaurant.\n"
    "{item_line}"
    " Describe the scene in 2-3 sentences. Include sensory details"
    " (lighting, sounds, atmosphere) and how they first see each other."
    " Do not instruct them to discuss any items."
)


def generate_date_premise(
    model: LanguageModel,
    agent_a_name: str,
    agent_b_name: str,
    item_b: str | None,
    day: int,
) -> str:
    """Generate a date-opening observation for agent_a about meeting agent_b.

    Args:
        model: Language model for generation.
        agent_a_name: The observing agent's name.
        agent_b_name: The partner's name.
        item_b: An item the partner is wearing/carrying (or None).
        day: Current simulation day number.

    Returns:
        A premise string describing the date opening from agent_a's perspective.
    """
    if item_b:
        item_line = f" {agent_b_name} is wearing {item_b}."
    else:
        item_line = ""

    prompt = _PREMISE_PROMPT_TEMPLATE.format(
        agent_a=agent_a_name,
        agent_b=agent_b_name,
        day=day,
        item_line=item_line,
    )
    raw = model.sample_text(prompt, max_tokens=200, temperature=0.8)

    if not raw.strip():
        return _fallback_premise(agent_a_name, agent_b_name, item_b, day)
    return raw.strip()


def _fallback_premise(
    agent_a_name: str,
    agent_b_name: str,
    item_b: str | None,
    day: int,
) -> str:
    """Deterministic fallback premise for dry-run / no-LLM mode."""
    base = (
        f"[Day {day}] {agent_a_name} arrives at a small café for a first"
        f" date with {agent_b_name}."
    )
    if item_b:
        base += f" {agent_b_name} is wearing {item_b}."
    return base


def generate_mutual_premises(
    model: LanguageModel,
    agent_a_name: str,
    agent_b_name: str,
    agent_a_mp: MarketplaceAgent,
    agent_b_mp: MarketplaceAgent,
    day: int,
    rng: random.Random | None = None,
) -> tuple[str, str]:
    """Generate date-opening premises for both partners.

    Each agent sees a premise that mentions one item their partner is wearing.

    Args:
        model: Language model for generation.
        agent_a_name: First agent's name.
        agent_b_name: Second agent's name.
        agent_a_mp: First agent's MarketplaceAgent (for inventory).
        agent_b_mp: Second agent's MarketplaceAgent (for inventory).
        day: Current simulation day.
        rng: Optional seeded RNG.

    Returns:
        A tuple (premise_for_a, premise_for_b).
    """
    item_b = pick_visible_item(agent_b_mp, rng)
    item_a = pick_visible_item(agent_a_mp, rng)

    premise_a = generate_date_premise(model, agent_a_name, agent_b_name, item_b, day)
    premise_b = generate_date_premise(model, agent_b_name, agent_a_name, item_a, day)

    return premise_a, premise_b
