"""Orchestrate N rounds of marketplace trading.

Builds a Concordia GameMaster wired with the MarketPlace component,
then drives trading through the Sequential engine.

Usage
-----
>>> result = run_market_session(
...     model=my_llm,
...     entities=player_entities,
...     marketplace_agents=mp_agents,
...     goods=goods_list,
...     n_rounds=5,
... )
>>> print(result.trade_history)
"""

from __future__ import annotations

import copy
import dataclasses
from collections.abc import Sequence
from typing import Any

from concordia.agents import entity_agent_with_logging
from concordia.associative_memory import basic_associative_memory
from concordia.components import agent as actor_components
from concordia.components import game_master as gm_components
from concordia.contrib.components.game_master.marketplace import (
    Good,
    MarketPlace,
    MarketplaceAgent,
)
from concordia.environment.engines import sequential
from concordia.language_model import language_model


# ---------------------------------------------------------------------------
# Result dataclass
# ---------------------------------------------------------------------------

@dataclasses.dataclass
class MarketSessionResult:
    """Outcome of a single market session (N rounds of trading)."""

    trade_history: list[dict[str, Any]]
    """Per-order log entries produced by MarketPlace._logtrade_history."""

    price_history: list[dict[str, float]]
    """Per-round clearing prices, one dict per round (good_id -> price)."""

    agents: list[MarketplaceAgent]
    """Final MarketplaceAgent states (cash, inventory) after the session."""

    n_rounds: int
    """Number of trading rounds that were executed."""


# ---------------------------------------------------------------------------
# GM construction (mirrors the marketplace prefab pattern)
# ---------------------------------------------------------------------------

def _get_class_name(obj: object) -> str:
    return obj.__class__.__name__


def _build_marketplace_gm(
    model: language_model.LanguageModel,
    memory_bank: basic_associative_memory.AssociativeMemoryBank,
    player_names: list[str],
    marketplace_component: MarketPlace,
    n_rounds: int,
) -> entity_agent_with_logging.EntityAgentWithLogging:
    """Assemble a GameMaster entity wired to the MarketPlace component.

    This follows the same wiring pattern used by the marketplace GM prefab
    (``concordia.prefabs.game_master.marketplace.GameMaster.build``).  The
    MarketPlace component is registered in the slots for MAKE_OBSERVATION,
    NEXT_ACTION_SPEC, and RESOLVE so the ``SwitchAct`` component delegates
    those output-types directly to it.
    """
    name = "MarketplaceGM"

    # -- Standard GM components -----------------------------------------------
    instructions = gm_components.instructions.Instructions()
    examples_synchronous = gm_components.instructions.ExamplesSynchronous()
    player_characters = gm_components.instructions.PlayerCharacters(
        player_characters=player_names,
    )
    observation_to_memory = actor_components.observation.ObservationToMemory()
    observation = actor_components.observation.LastNObservations(
        history_length=100,
    )
    display_events = gm_components.event_resolution.DisplayEvents(model=model)
    terminator = gm_components.terminate.Terminate()

    # -- Assemble component map -----------------------------------------------
    # The MarketPlace component handles all four GM output types:
    #   MAKE_OBSERVATION, NEXT_ACTING, NEXT_ACTION_SPEC, RESOLVE
    # Its _handle_next_acting() returns one agent at a time (round-robin).
    observation_component_key = (
        actor_components.observation.DEFAULT_OBSERVATION_COMPONENT_KEY
    )
    display_events_key = "display_events"
    terminator_key = gm_components.terminate.DEFAULT_TERMINATE_COMPONENT_KEY

    components: dict[str, Any] = {
        _get_class_name(instructions): instructions,
        _get_class_name(examples_synchronous): examples_synchronous,
        "player_characters": player_characters,
        terminator_key: terminator,
        _get_class_name(observation_to_memory): observation_to_memory,
        display_events_key: display_events,
        observation_component_key: observation,
        actor_components.memory.DEFAULT_MEMORY_COMPONENT_KEY: (
            actor_components.memory.AssociativeMemory(memory_bank=memory_bank)
        ),
        # MarketPlace fills all four experiment-component slots
        gm_components.make_observation.DEFAULT_MAKE_OBSERVATION_COMPONENT_KEY: (
            marketplace_component
        ),
        gm_components.next_acting.DEFAULT_NEXT_ACTING_COMPONENT_KEY: (
            marketplace_component
        ),
        gm_components.next_acting.DEFAULT_NEXT_ACTION_SPEC_COMPONENT_KEY: (
            marketplace_component
        ),
        gm_components.switch_act.DEFAULT_RESOLUTION_COMPONENT_KEY: (
            marketplace_component
        ),
    }

    component_order = list(components.keys())

    act_component = gm_components.switch_act.SwitchAct(
        model=model,
        entity_names=player_names,
        component_order=component_order,
    )

    game_master = entity_agent_with_logging.EntityAgentWithLogging(
        agent_name=name,
        act_component=act_component,
        context_components=components,
    )
    return game_master


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def run_market_session(
    model: language_model.LanguageModel,
    entities: Sequence[entity_agent_with_logging.EntityAgentWithLogging],
    marketplace_agents: Sequence[MarketplaceAgent],
    goods: Sequence[Good],
    n_rounds: int = 5,
    market_type: str = "clearing_house",
    embedder=None,
    verbose: bool = True,
    replenish_producers: bool = False,
) -> MarketSessionResult:
    """Run *n_rounds* of marketplace trading.

    Parameters
    ----------
    model:
        Language model used by the GM (and indirectly by entities).
    entities:
        Concordia ``EntityAgentWithLogging`` instances that will act as
        the trading agents.  Their names **must** match the ``name`` fields
        of the corresponding *marketplace_agents*.
    marketplace_agents:
        ``MarketplaceAgent`` objects with role, cash, and inventory info
        that the MarketPlace component uses for bookkeeping.
    goods:
        The ``Good`` objects available in this session.
    n_rounds:
        How many full trading rounds to run.
    market_type:
        ``"clearing_house"`` (dynamic prices) or ``"fixed_prices"``.
    embedder:
        Sentence embedder callable ``str -> np.ndarray``.  If *None* a
        trivial zero-vector embedder is used (sufficient for Phase 1
        where memory retrieval quality is not critical).
    verbose:
        Passed through to ``Sequential.run_loop`` for console output.
    replenish_producers:
        If *True*, reset producer inventories in the returned agents back
        to their original levels (from *marketplace_agents*).  Consumer
        inventories and all cash balances are left as-is.  This is needed
        for multi-day simulations where the paper runs fresh marketplace
        sessions each day while producers restock between days.

    Returns
    -------
    MarketSessionResult
        Aggregated results of the session.
    """
    # -- Fallback embedder (Phase 1: memory retrieval not critical) ----------
    if embedder is None:
        import numpy as np
        def embedder(text: str) -> np.ndarray:
            return np.zeros(8)

    player_names = [entity.name for entity in entities]

    # Deep-copy marketplace agents so the caller's originals are untouched.
    mp_agents = [copy.deepcopy(a) for a in marketplace_agents]
    goods_copy = [copy.deepcopy(g) for g in goods]

    # Snapshot original producer inventories for replenishment.
    if replenish_producers:
        _original_producer_inventories: dict[str, dict[str, int]] = {
            a.name: copy.deepcopy(a.inventory)
            for a in mp_agents
            if a.role == "producer"
        }

    # -- Create the MarketPlace component ------------------------------------
    marketplace = MarketPlace(
        acting_player_names=player_names,
        agents=mp_agents,
        goods=goods_copy,
        market_type=market_type,
    )

    # -- Build the GM --------------------------------------------------------
    gm_memory_bank = basic_associative_memory.AssociativeMemoryBank(
        sentence_embedder=embedder,
        allow_duplicates=True,
    )
    game_master = _build_marketplace_gm(
        model=model,
        memory_bank=gm_memory_bank,
        player_names=player_names,
        marketplace_component=marketplace,
        n_rounds=n_rounds,
    )

    # -- Compute max_steps ---------------------------------------------------
    # The Sequential engine loop runs one step per entity-action.
    # In each step the engine:
    #   1. Makes observations for all entities
    #   2. Asks the GM who acts next (NextActingAllEntities returns them all
    #      but the Sequential engine picks one via next_acting)
    #   3. The chosen entity acts
    #   4. The GM resolves the action
    #
    # The MarketPlace._handle_next_acting cycles through players one at a
    # time.  After all players have acted, _resolve clears the market for
    # that round.  So each round needs len(entities) steps.
    max_steps = n_rounds * len(entities)

    # -- Run the simulation --------------------------------------------------
    engine = sequential.Sequential()
    log: list[dict[str, Any]] = []
    engine.run_loop(
        game_masters=[game_master],
        entities=list(entities),
        premise="A new marketplace session begins.",
        max_steps=max_steps,
        verbose=verbose,
        log=log,
    )

    # -- Collect results -----------------------------------------------------
    # Retrieve final agent states from the MarketPlace component.
    mp_state = marketplace.get_state()
    final_agents = [
        MarketplaceAgent(**agent_data)
        for agent_data in mp_state["agents"].values()
    ]

    # -- Optionally replenish producer inventories for next day --------------
    if replenish_producers:
        for agent in final_agents:
            if agent.role == "producer" and agent.name in _original_producer_inventories:
                agent.inventory = copy.deepcopy(
                    _original_producer_inventories[agent.name]
                )

    return MarketSessionResult(
        trade_history=list(marketplace.trade_history),
        price_history=list(marketplace.history),
        agents=final_agents,
        n_rounds=n_rounds,
    )
