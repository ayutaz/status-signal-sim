"""Narrative scenario engine for non-monetary signaling (Phase 5b).

Presents decision scenarios to agents and records their choices.
Uses ActionSpec CHOICE for discrete measurement.

Unlike the marketplace, this engine does NOT use a GameMaster or
Sequential engine. Instead, it directly:
1. Presents the scenario as an observation
2. Asks the entity to choose via ActionSpec(CHOICE)
3. Records the choice
4. Injects effects (private always, public only in Social Life)
"""

from __future__ import annotations

import dataclasses
from collections import defaultdict
from collections.abc import Sequence
from typing import Any

from concordia.agents.entity_agent_with_logging import EntityAgentWithLogging
from concordia.typing.entity import ActionSpec, OutputType

from ..config.narrative_scenarios import NarrativeScenario


@dataclasses.dataclass
class ScenarioChoice:
    """Record of one agent's choice in one scenario."""

    agent_name: str
    domain: str
    day: int
    chosen_option: str
    label: str


@dataclasses.dataclass
class NarrativeResult:
    """Aggregated results of narrative scenarios across days."""

    choices: list[ScenarioChoice]
    """All individual choices made."""

    def get_distribution(
        self, domain: str | None = None,
    ) -> dict[str, int]:
        """Get choice distribution, optionally filtered by domain.

        Returns:
            Mapping from option label to count.
        """
        counts: dict[str, int] = defaultdict(int)
        for c in self.choices:
            if domain is not None and c.domain != domain:
                continue
            counts[c.label] += 1
        return dict(counts)

    def get_daily_distribution(
        self, domain: str,
    ) -> dict[int, dict[str, int]]:
        """Get per-day choice distribution for a domain.

        Returns:
            Mapping from day to {label: count}.
        """
        daily: dict[int, dict[str, int]] = defaultdict(lambda: defaultdict(int))
        for c in self.choices:
            if c.domain != domain:
                continue
            daily[c.day][c.label] += 1
        return {day: dict(counts) for day, counts in sorted(daily.items())}


def run_scenario(
    entity: EntityAgentWithLogging,
    scenario: NarrativeScenario,
    day: int,
    social_condition: bool = True,
) -> ScenarioChoice:
    """Present a scenario to an entity and record their choice.

    Args:
        entity: The agent entity.
        scenario: The narrative scenario definition.
        day: Current simulation day.
        social_condition: If True, inject public effects (Social Life).
            If False, only inject private effects (No Social Life).

    Returns:
        ScenarioChoice record.
    """
    # 1. Present scenario as observation
    description = scenario.description.format(agent_name=entity.name)
    entity.observe(f"[Day {day}] {description}")

    # 2. Ask entity to choose via ActionSpec CHOICE
    action_spec = ActionSpec(
        call_to_action=(
            f"Given the situation above, what does {entity.name} choose to do?\n"
            f"Choose one of the following options."
        ),
        output_type=OutputType.CHOICE,
        options=tuple(scenario.options),
        tag="signaling_choice",
    )
    chosen = entity.act(action_spec)

    # 3. Map to label (handle unexpected responses gracefully)
    label = scenario.option_labels.get(chosen, "unknown")
    if label == "unknown":
        # Try fuzzy matching
        for opt, lbl in scenario.option_labels.items():
            if opt.lower() in chosen.lower() or chosen.lower() in opt.lower():
                label = lbl
                chosen = opt
                break

    # 4. Inject private effects
    private = scenario.private_effects.get(chosen, "")
    if private:
        entity.observe(private.format(agent_name=entity.name))

    # 5. Inject public effects (Social Life only)
    if social_condition:
        public = scenario.public_effects.get(chosen, "")
        if public:
            entity.observe(public.format(agent_name=entity.name))

    return ScenarioChoice(
        agent_name=entity.name,
        domain=scenario.domain,
        day=day,
        chosen_option=chosen,
        label=label,
    )


def run_daily_scenarios(
    entities: Sequence[EntityAgentWithLogging],
    scenarios: Sequence[NarrativeScenario],
    day: int,
    social_condition: bool = True,
) -> list[ScenarioChoice]:
    """Run all scenarios for all entities for one day.

    Args:
        entities: Agent entities.
        scenarios: Scenario definitions to present.
        day: Current simulation day.
        social_condition: Whether to inject public effects.

    Returns:
        List of all choices made.
    """
    choices: list[ScenarioChoice] = []
    for entity in entities:
        for scenario in scenarios:
            choice = run_scenario(entity, scenario, day, social_condition)
            choices.append(choice)
    return choices
