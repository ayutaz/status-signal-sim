"""Post-date reflection generation.

After each first-date conversation, agents generate a brief reflection
about their experience. This reflection is added to their associative
memory, shaping future marketplace decisions via the "weight of precedent"
mechanism described in the paper.
"""

from __future__ import annotations

from concordia.agents.entity_agent_with_logging import EntityAgentWithLogging
from concordia.language_model.language_model import LanguageModel


_REFLECTION_PROMPT_TEMPLATE = (
    "{agent_name} just finished a first date with {partner_name} on day"
    " {day}. Reflect briefly (2-3 sentences) on the experience from"
    " {agent_name}'s perspective. What were their impressions of"
    " {partner_name}? How did the conversation go? What stood out?"
)


def generate_reflection(
    model: LanguageModel,
    agent_name: str,
    partner_name: str,
    day: int,
) -> str:
    """Generate a post-date reflection for an agent.

    Args:
        model: Language model for generation.
        agent_name: The reflecting agent's name.
        partner_name: The date partner's name.
        day: Current simulation day number.

    Returns:
        A reflection string.
    """
    prompt = _REFLECTION_PROMPT_TEMPLATE.format(
        agent_name=agent_name,
        partner_name=partner_name,
        day=day,
    )
    raw = model.sample_text(prompt, max_tokens=200, temperature=0.8)

    if not raw.strip():
        return _fallback_reflection(agent_name, partner_name, day)
    return raw.strip()


def _fallback_reflection(
    agent_name: str,
    partner_name: str,
    day: int,
) -> str:
    """Deterministic fallback reflection for dry-run / no-LLM mode."""
    return (
        f"[Day {day}] {agent_name} reflected on the date with"
        f" {partner_name}. It was an interesting conversation."
    )


def apply_reflection(
    model: LanguageModel,
    entity: EntityAgentWithLogging,
    partner_name: str,
    day: int,
) -> str:
    """Generate a reflection and inject it into the agent's memory.

    Args:
        model: Language model for generation.
        entity: The entity agent to receive the reflection.
        partner_name: The date partner's name.
        day: Current simulation day number.

    Returns:
        The reflection string that was generated and observed.
    """
    reflection = generate_reflection(model, entity.name, partner_name, day)
    entity.observe(f"[Reflection] {reflection}")
    return reflection
