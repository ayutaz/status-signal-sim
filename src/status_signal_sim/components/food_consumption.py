"""Daily food consumption logic.

After each day's marketplace trading, agents must eat.  If a consumer
has food in their inventory the cheapest item is consumed first.
Otherwise the agent goes hungry and receives a negative observation.
"""

from __future__ import annotations

from collections.abc import Sequence

from concordia.agents.entity_agent_with_logging import EntityAgentWithLogging
from concordia.contrib.components.game_master.marketplace import MarketplaceAgent


# ---------------------------------------------------------------------------
# Food item constants (derived from FULL_CATALOG)
# ---------------------------------------------------------------------------

FOOD_ITEM_IDS: set[str] = {"Street Taco", "Restaurant Dinner", "Fine Dining"}

#: Ordered from lowest to highest quality -- cheapest is consumed first.
FOOD_QUALITY_ORDER: list[str] = ["Street Taco", "Restaurant Dinner", "Fine Dining"]


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def process_food_consumption(
    entities: Sequence[EntityAgentWithLogging],
    marketplace_agents: Sequence[MarketplaceAgent],
    day: int,
) -> dict[str, str]:
    """Consume one food item per consumer at end of day.

    For each consumer in *marketplace_agents* the function:

    1. Looks for any food item in their inventory.
    2. Removes one unit of the **lowest quality** food available.
    3. Adds an observation to the matching entity.

    If the consumer has no food at all a hunger observation is recorded
    instead.

    Args:
        entities: Entity agents (used for ``.observe()``).  The matching
            entity is found by comparing ``entity.name`` to the
            marketplace agent's ``name``.
        marketplace_agents: Mutable marketplace agent objects.  Inventories
            are modified in-place.
        day: Current day number (used in observation text).

    Returns:
        Mapping of agent name to the observation string that was emitted.
    """
    # Build a quick lookup from name -> entity so we don't search every time.
    entity_by_name: dict[str, EntityAgentWithLogging] = {
        entity.name: entity for entity in entities
    }

    results: dict[str, str] = {}

    for agent in marketplace_agents:
        if agent.role != "consumer":
            continue

        # Find the cheapest food item the agent owns.
        food_id = _pick_cheapest_food(agent.inventory)

        if food_id is not None:
            # Consume one unit.
            agent.inventory[food_id] -= 1
            if agent.inventory[food_id] <= 0:
                del agent.inventory[food_id]

            observation = f"[Day {day}] {agent.name} ate {food_id} for dinner."
        else:
            observation = (
                f"[Day {day}] {agent.name} went hungry today and feels weak."
            )

        # Deliver the observation to the matching entity (if present).
        entity = entity_by_name.get(agent.name)
        if entity is not None:
            entity.observe(observation)

        results[agent.name] = observation

    return results


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _pick_cheapest_food(inventory: dict[str, int]) -> str | None:
    """Return the food ID with the lowest quality that the agent owns.

    Returns ``None`` when the agent has no food items.
    """
    for food_id in FOOD_QUALITY_ORDER:
        if inventory.get(food_id, 0) > 0:
            return food_id
    return None
