"""Generate and apply daily life events for agents between marketplace sessions.

In the paper (Cross et al., 2026), each agent experiences 3 random daily events
per day that get added to their memory, enriching the context for their
marketplace decisions.
"""

from collections.abc import Sequence

from concordia.agents.entity_agent_with_logging import EntityAgentWithLogging
from concordia.language_model.language_model import LanguageModel

_EVENT_PROMPT_TEMPLATE = (
    "Generate {n_events} short, mundane daily life events for a person named"
    " {agent_name} on day {day} of their life in a small town. Each event"
    " should be one sentence describing an everyday activity (e.g., going to"
    " work, meeting a friend for coffee, cooking dinner, walking the dog)."
    " List each event on its own line, numbered 1 through {n_events}."
)


def _parse_events(raw: str, n_events: int) -> list[str]:
    """Extract individual event sentences from the LLM response."""
    events: list[str] = []
    for line in raw.splitlines():
        line = line.strip()
        if not line:
            continue
        # Strip leading numbering like "1.", "1)", "1:", "1 -", etc.
        for sep in (".", ")", ":", "-"):
            stripped = line.lstrip("0123456789 ")
            if stripped and stripped[0] == sep:
                line = stripped[1:].strip()
                break
            # Also handle "1. text" pattern directly
            if line and line[0].isdigit():
                parts = line.split(sep, 1)
                if len(parts) == 2 and parts[0].strip().isdigit():
                    line = parts[1].strip()
                    break
        if line:
            events.append(line)
    return events[:n_events]


def _fallback_events(agent_name: str, day: int, n_events: int) -> list[str]:
    """Return generic placeholder events for dry-run / no-LLM mode."""
    return [
        f"[Day {day}] {agent_name} went about their daily routine."
    ] * n_events


def generate_daily_events(
    model: LanguageModel,
    agent_name: str,
    day: int,
    n_events: int = 3,
) -> list[str]:
    """Use the LLM to generate *n_events* daily life events for *agent_name*.

    Each event is a single sentence describing a mundane daily activity.
    When the model returns an empty string (e.g. ``NoLanguageModel`` dry-run),
    deterministic fallback events are returned instead.

    Args:
        model: A Concordia ``LanguageModel`` instance.
        agent_name: Display name of the agent (e.g. ``"Alice Chen"``).
        day: The simulation day number (1-indexed).
        n_events: How many events to generate.

    Returns:
        A list of *n_events* event strings.
    """
    prompt = _EVENT_PROMPT_TEMPLATE.format(
        n_events=n_events, agent_name=agent_name, day=day
    )
    raw = model.sample_text(prompt, max_tokens=300, temperature=0.9)

    if not raw.strip():
        return _fallback_events(agent_name, day, n_events)

    events = _parse_events(raw, n_events)

    # If the model returned fewer events than requested, pad with fallback.
    while len(events) < n_events:
        events.append(
            f"[Day {day}] {agent_name} went about their daily routine."
        )
    return events


def apply_daily_events(
    model: LanguageModel,
    entities: Sequence[EntityAgentWithLogging],
    day: int,
    n_events: int = 3,
) -> dict[str, list[str]]:
    """Generate daily events for each entity and feed them as observations.

    For every entity, *n_events* events are generated via the LLM and each
    event is passed to ``entity.observe()`` so it enters the agent's memory.

    Args:
        model: A Concordia ``LanguageModel`` instance.
        entities: The agent entities to process.
        day: The simulation day number (1-indexed).
        n_events: How many events per agent.

    Returns:
        A dict mapping each agent's name to the list of events generated.
    """
    all_events: dict[str, list[str]] = {}
    for entity in entities:
        events = generate_daily_events(model, entity.name, day, n_events)
        for event in events:
            entity.observe(event)
        all_events[entity.name] = events
    return all_events
