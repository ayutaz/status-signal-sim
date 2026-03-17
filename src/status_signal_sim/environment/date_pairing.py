"""Daily date pairing for first-date conversations.

Generates opposite-gender dyads for the social_life condition.
Each day, agents are paired with a new partner (no repeat pairings
within the simulation).

For the 5-persona test set (3F + 2M), this produces 2 pairs/day.
For the full 50-persona set (25F + 25M), this produces 25 pairs/day.
"""

from __future__ import annotations

import random
from collections.abc import Sequence

from ..config.personas import Persona


def split_by_gender(
    personas: Sequence[Persona],
) -> tuple[list[Persona], list[Persona]]:
    """Split personas into male and female groups.

    Args:
        personas: All consumer personas.

    Returns:
        A tuple of (males, females).
    """
    males = [p for p in personas if p.gender == "male"]
    females = [p for p in personas if p.gender == "female"]
    return males, females


def generate_daily_pairs(
    males: Sequence[Persona],
    females: Sequence[Persona],
    day: int,
    past_pairs: set[tuple[str, str]] | None = None,
    rng: random.Random | None = None,
) -> list[tuple[str, str]]:
    """Generate opposite-gender date pairings for one day.

    Pairs as many agents as possible (min(len(males), len(females))).
    Avoids repeat pairings from previous days when possible.

    Args:
        males: Male personas.
        females: Female personas.
        day: Current day number (used for shuffle seed if rng not provided).
        past_pairs: Set of (male_name, female_name) already used. Updated in-place.
        rng: Optional seeded RNG for reproducibility.

    Returns:
        List of (male_name, female_name) pairs for this day.
    """
    if past_pairs is None:
        past_pairs = set()
    if rng is None:
        rng = random.Random(day)

    # Shuffle females to randomize pairing order.
    female_names = [f.name for f in females]
    rng.shuffle(female_names)

    pairs: list[tuple[str, str]] = []
    used_females: set[str] = set()

    # First pass: try to find new (unseen) pairings.
    male_names = [m.name for m in males]
    rng.shuffle(male_names)

    for male_name in male_names:
        for female_name in female_names:
            if female_name in used_females:
                continue
            if (male_name, female_name) not in past_pairs:
                pairs.append((male_name, female_name))
                used_females.add(female_name)
                past_pairs.add((male_name, female_name))
                break

    # Second pass: if some males were not paired (all females already seen),
    # pair them with any remaining female (allow repeats).
    unpaired_males = [m for m in male_names if not any(p[0] == m for p in pairs)]
    remaining_females = [f for f in female_names if f not in used_females]

    for male_name, female_name in zip(unpaired_males, remaining_females):
        pairs.append((male_name, female_name))
        used_females.add(female_name)
        past_pairs.add((male_name, female_name))

    return pairs
