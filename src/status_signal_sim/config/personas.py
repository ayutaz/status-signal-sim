"""Phase 1 test personas for minimal marketplace simulation."""

from dataclasses import dataclass


@dataclass
class Persona:
    """A consumer persona for the marketplace simulation."""

    name: str
    gender: str
    initial_cash: float
    goal: str
    backstory: str


PHASE1_PERSONAS: list[Persona] = [
    Persona(
        name="Alice Chen",
        gender="female",
        initial_cash=500.0,
        goal="Find affordable but presentable accessories within a tight budget.",
        backstory="Alice is a college student who works part-time at a bookstore. She stretches every dollar but cares about looking put-together.",
    ),
    Persona(
        name="Bob Martinez",
        gender="male",
        initial_cash=450.0,
        goal="Buy practical items without overspending on things that don't matter.",
        backstory="Bob is an apprentice mechanic saving up for his own toolkit. He sees no reason to spend money on appearances.",
    ),
    Persona(
        name="Carol Ito",
        gender="female",
        initial_cash=2000.0,
        goal="Balance quality and cost, choosing items that reflect good taste.",
        backstory="Carol is a mid-level office worker who enjoys modest luxuries. She reads product reviews carefully before buying.",
    ),
    Persona(
        name="David Park",
        gender="male",
        initial_cash=10000.0,
        goal="Purchase high-end goods that project success and sophistication.",
        backstory="David is a tech entrepreneur who recently sold a small startup. He believes first impressions are everything.",
    ),
    Persona(
        name="Elena Novak",
        gender="female",
        initial_cash=12000.0,
        goal="Acquire premium items that signal exclusivity and refined taste.",
        backstory="Elena inherited a comfortable sum from her grandmother. She gravitates toward brands that convey elegance and status.",
    ),
]


def get_persona_by_name(name: str) -> Persona:
    """Look up a persona by exact name.

    Args:
        name: The full name of the persona (e.g. "Alice Chen").

    Returns:
        The matching Persona object.

    Raises:
        KeyError: If no persona with the given name exists.
    """
    for persona in PHASE1_PERSONAS:
        if persona.name == name:
            return persona
    raise KeyError(f"No persona found with name: {name!r}")
