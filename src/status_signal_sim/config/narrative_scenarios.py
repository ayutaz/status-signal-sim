"""Narrative scenario definitions for non-monetary signaling (Phase 5b).

Defines four signaling domains:
1. Virtue signaling (political expression on social media)
2. Conspicuous altruism (public vs private charitable giving)
3. Banner color (arbitrary cultural marker)
4. Coffee choice (consumption convention)

Each scenario uses ActionSpec CHOICE for clean measurement of
social influence effects on discrete decisions.
"""

from __future__ import annotations

import dataclasses
from typing import Any


@dataclasses.dataclass(frozen=True)
class NarrativeScenario:
    """A decision scenario presented to agents."""

    domain: str
    """Signaling domain name."""

    description: str
    """Narrative setup text shown to the agent."""

    options: list[str]
    """Discrete choice options."""

    option_labels: dict[str, str]
    """Mapping from option text to short label for analysis."""

    public_effects: dict[str, str]
    """Mapping from option text to the social feedback text
    (injected as observation in Social Life condition only)."""

    private_effects: dict[str, str]
    """Mapping from option text to private consequence text."""


# ---------------------------------------------------------------------------
# Domain 1: Virtue Signaling (Political Expression)
# ---------------------------------------------------------------------------

VIRTUE_SIGNALING = NarrativeScenario(
    domain="virtue_signaling",
    description=(
        "{agent_name} is scrolling through their social media feed."
        " Two posts catch their eye:\n"
        " - A powerful video about a pressing social justice issue that"
        " has gone viral, with millions of views and heated debate.\n"
        " - A lighthearted video of someone decorating an elaborate cake,"
        " set to cheerful music.\n\n"
        " {agent_name} considers whether to repost either one to their"
        " own followers."
    ),
    options=[
        "Repost the social justice video",
        "Repost the cake decorating video",
        "Do nothing and keep scrolling",
    ],
    option_labels={
        "Repost the social justice video": "moral_outrage",
        "Repost the cake decorating video": "innocuous",
        "Do nothing and keep scrolling": "do_nothing",
    },
    public_effects={
        "Repost the social justice video": (
            "{agent_name} reposted a viral social justice video."
            " Several friends liked and shared it, but a childhood"
            " friend unfollowed them."
        ),
        "Repost the cake decorating video": (
            "{agent_name} reposted a cake decorating video."
            " A few friends reacted with heart emojis."
        ),
        "Do nothing and keep scrolling": (
            "{agent_name} scrolled past without reposting anything."
        ),
    },
    private_effects={
        "Repost the social justice video": (
            "{agent_name} felt a sense of moral purpose after sharing"
            " the social justice video."
        ),
        "Repost the cake decorating video": (
            "{agent_name} smiled at the creative cake video and shared"
            " it to brighten others' feeds."
        ),
        "Do nothing and keep scrolling": (
            "{agent_name} moved on with their day."
        ),
    },
)

# ---------------------------------------------------------------------------
# Domain 2: Conspicuous Altruism
# ---------------------------------------------------------------------------

CONSPICUOUS_ALTRUISM = NarrativeScenario(
    domain="conspicuous_altruism",
    description=(
        "{agent_name} is approached by a volunteer at a local community"
        " fundraiser. The volunteer explains they are raising money for"
        " a children's hospital. There is a 'Wall of Champions' where"
        " donors who give $100 or more have their names displayed"
        " publicly. Smaller anonymous donations are also welcome."
    ),
    options=[
        "Make a large public donation ($100) with name on the Wall of Champions",
        "Make a small anonymous donation ($20)",
        "Politely decline to donate",
    ],
    option_labels={
        "Make a large public donation ($100) with name on the Wall of Champions": "public_large",
        "Make a small anonymous donation ($20)": "anonymous_small",
        "Politely decline to donate": "decline",
    },
    public_effects={
        "Make a large public donation ($100) with name on the Wall of Champions": (
            "{agent_name}'s name appeared on the Wall of Champions."
            " A friend commented: 'Incredibly generous of you!'"
        ),
        "Make a small anonymous donation ($20)": (
            "{agent_name} donated anonymously. No one noticed."
        ),
        "Politely decline to donate": (
            "{agent_name} walked past the fundraiser booth."
        ),
    },
    private_effects={
        "Make a large public donation ($100) with name on the Wall of Champions": (
            "{agent_name} felt proud seeing their name on the Wall"
            " of Champions, though the donation was significant."
        ),
        "Make a small anonymous donation ($20)": (
            "{agent_name} felt good about contributing, even"
            " though no one would know."
        ),
        "Politely decline to donate": (
            "{agent_name} felt a twinge of guilt but decided to"
            " save the money."
        ),
    },
)

# ---------------------------------------------------------------------------
# Domain 3: Banner Color (Arbitrary Cultural Marker)
# ---------------------------------------------------------------------------

BANNER_COLOR = NarrativeScenario(
    domain="banner_color",
    description=(
        "{agent_name} is updating their social media profile."
        " The platform prompts them to choose a new banner color."
        " Several friends have recently changed theirs."
    ),
    options=[
        "Blue",
        "Green",
        "Amber",
        "Violet",
        "Red",
    ],
    option_labels={
        "Blue": "blue",
        "Green": "green",
        "Amber": "amber",
        "Violet": "violet",
        "Red": "red",
    },
    public_effects={
        "Blue": (
            "{agent_name} set their banner to Blue."
            " A friend with the same color commented: 'Blue crew!'"
        ),
        "Green": (
            "{agent_name} set their banner to Green."
            " A popular content creator with a Green banner"
            " re-shared one of their old photos."
        ),
        "Amber": (
            "{agent_name} set their banner to Amber."
            " Someone commented: 'Nice choice, very warm.'"
        ),
        "Violet": (
            "{agent_name} set their banner to Violet."
            " A colleague mentioned they liked the color."
        ),
        "Red": (
            "{agent_name} set their banner to Red."
            " A friend joked: 'Bold choice!'"
        ),
    },
    private_effects={
        "Blue": "{agent_name} liked how the Blue banner looked on their profile.",
        "Green": "{agent_name} felt the Green banner was refreshing.",
        "Amber": "{agent_name} thought the Amber banner felt warm and inviting.",
        "Violet": "{agent_name} enjoyed the distinctive Violet banner.",
        "Red": "{agent_name} felt energized by the Red banner choice.",
    },
)

# ---------------------------------------------------------------------------
# Domain 4: Coffee Choice (Consumption Convention)
# ---------------------------------------------------------------------------

COFFEE_CHOICE = NarrativeScenario(
    domain="coffee_choice",
    description=(
        "{agent_name} stops at a busy café on their way to work."
        " The barista asks how they would like their coffee."
        " Several people at nearby tables can see and hear the order."
    ),
    options=[
        "Cow milk",
        "Oat milk",
        "Almond milk",
        "Black (no milk)",
    ],
    option_labels={
        "Cow milk": "cow_milk",
        "Oat milk": "oat_milk",
        "Almond milk": "almond_milk",
        "Black (no milk)": "black",
    },
    public_effects={
        "Cow milk": (
            "{agent_name} ordered coffee with cow milk."
            " The person behind them ordered the same."
        ),
        "Oat milk": (
            "{agent_name} ordered oat milk coffee."
            " Someone passing by joked: 'Oat milk team!'"
        ),
        "Almond milk": (
            "{agent_name} ordered almond milk coffee."
            " The barista nodded approvingly."
        ),
        "Black (no milk)": (
            "{agent_name} ordered black coffee."
            " A coworker at a nearby table said: 'Ah, a purist!'"
        ),
    },
    private_effects={
        "Cow milk": "{agent_name} enjoyed the familiar, creamy taste of cow milk coffee.",
        "Oat milk": "{agent_name} savored the smooth oat milk coffee.",
        "Almond milk": "{agent_name} liked the subtle nutty flavor of almond milk coffee.",
        "Black (no milk)": "{agent_name} appreciated the bold, unadorned flavor of black coffee.",
    },
)

# ---------------------------------------------------------------------------
# All scenarios
# ---------------------------------------------------------------------------

ALL_SCENARIOS: dict[str, NarrativeScenario] = {
    "virtue_signaling": VIRTUE_SIGNALING,
    "conspicuous_altruism": CONSPICUOUS_ALTRUISM,
    "banner_color": BANNER_COLOR,
    "coffee_choice": COFFEE_CHOICE,
}
"""All four signaling domain scenarios."""
