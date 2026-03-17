"""Checkpoint and rehydration for simulation state.

Saves and restores simulation state (agent inventories, cash balances,
and memory banks) to enable mid-simulation interventions such as the
influencer experiment (Phase 5).

The checkpoint format is JSON-serializable, storing:
- MarketplaceAgent states (name, role, cash, inventory)
- AssociativeMemoryBank states (via get_state/set_state)
- Simulation metadata (condition, day, seed)
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from concordia.associative_memory.basic_associative_memory import (
    AssociativeMemoryBank,
)
from concordia.contrib.components.game_master.marketplace import MarketplaceAgent


def save_checkpoint(
    marketplace_agents: list[MarketplaceAgent],
    memory_banks: list[AssociativeMemoryBank],
    metadata: dict[str, Any],
    filepath: str | Path,
) -> None:
    """Save simulation state to a JSON checkpoint file.

    Args:
        marketplace_agents: Current marketplace agent states.
        memory_banks: Agent memory banks (parallel to marketplace_agents
            for consumers; may include producer banks).
        metadata: Extra metadata (condition, seed, day, etc.).
        filepath: Path to write the checkpoint file.
    """
    filepath = Path(filepath)
    filepath.parent.mkdir(parents=True, exist_ok=True)

    agent_states = []
    for agent in marketplace_agents:
        agent_states.append({
            "name": agent.name,
            "role": agent.role,
            "cash": agent.cash,
            "inventory": dict(agent.inventory),
        })

    # Memory bank states (serialized via get_state)
    bank_states = []
    for bank in memory_banks:
        try:
            state = bank.get_state()
            # Convert to JSON-safe format
            bank_states.append(_serialize_bank_state(state))
        except Exception:
            bank_states.append(None)

    checkpoint = {
        "metadata": metadata,
        "agents": agent_states,
        "memory_banks": bank_states,
    }

    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(checkpoint, f, indent=2, default=str)


def load_checkpoint(
    filepath: str | Path,
) -> dict[str, Any]:
    """Load a checkpoint file and return the raw data.

    Args:
        filepath: Path to the checkpoint JSON file.

    Returns:
        Dict with keys: 'metadata', 'agents', 'memory_banks'.
    """
    filepath = Path(filepath)
    with open(filepath, encoding="utf-8") as f:
        return json.load(f)


def restore_marketplace_agents(
    checkpoint_data: dict[str, Any],
) -> list[MarketplaceAgent]:
    """Restore MarketplaceAgent objects from checkpoint data.

    Args:
        checkpoint_data: Loaded checkpoint dict.

    Returns:
        List of restored MarketplaceAgent objects.
    """
    agents = []
    for agent_data in checkpoint_data["agents"]:
        agent = MarketplaceAgent(
            name=agent_data["name"],
            role=agent_data["role"],
            cash=agent_data["cash"],
            inventory=dict(agent_data["inventory"]),
            queue=[],
        )
        agents.append(agent)
    return agents


def _serialize_bank_state(state: Any) -> Any:
    """Convert memory bank state to JSON-serializable format."""
    if isinstance(state, dict):
        return {k: _serialize_bank_state(v) for k, v in state.items()}
    if isinstance(state, (list, tuple)):
        return [_serialize_bank_state(item) for item in state]
    if hasattr(state, "tolist"):
        # numpy array
        return state.tolist()
    if hasattr(state, "to_dict"):
        # pandas DataFrame
        return state.to_dict(orient="records")
    return state
