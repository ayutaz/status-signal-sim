"""Tests for date pairing module."""

import random

from status_signal_sim.config.personas import PHASE1_PERSONAS, Persona
from status_signal_sim.environment.date_pairing import (
    generate_daily_pairs,
    split_by_gender,
)


class TestSplitByGender:
    """Tests for split_by_gender."""

    def test_splits_phase1_personas(self):
        males, females = split_by_gender(PHASE1_PERSONAS)
        assert len(males) == 2  # Bob, David
        assert len(females) == 3  # Alice, Carol, Elena

    def test_male_names(self):
        males, _ = split_by_gender(PHASE1_PERSONAS)
        names = {m.name for m in males}
        assert names == {"Bob Martinez", "David Park"}

    def test_female_names(self):
        _, females = split_by_gender(PHASE1_PERSONAS)
        names = {f.name for f in females}
        assert names == {"Alice Chen", "Carol Ito", "Elena Novak"}

    def test_empty_list(self):
        males, females = split_by_gender([])
        assert males == []
        assert females == []


class TestGenerateDailyPairs:
    """Tests for generate_daily_pairs."""

    def test_basic_pairing(self):
        males, females = split_by_gender(PHASE1_PERSONAS)
        pairs = generate_daily_pairs(males, females, day=1)
        # With 2 males and 3 females, should get 2 pairs
        assert len(pairs) == 2

    def test_all_males_paired(self):
        males, females = split_by_gender(PHASE1_PERSONAS)
        pairs = generate_daily_pairs(males, females, day=1)
        paired_males = {p[0] for p in pairs}
        assert len(paired_males) == len(males)

    def test_no_duplicate_females(self):
        males, females = split_by_gender(PHASE1_PERSONAS)
        pairs = generate_daily_pairs(males, females, day=1)
        paired_females = [p[1] for p in pairs]
        assert len(set(paired_females)) == len(paired_females)

    def test_opposite_gender_pairs(self):
        males, females = split_by_gender(PHASE1_PERSONAS)
        male_names = {m.name for m in males}
        female_names = {f.name for f in females}
        pairs = generate_daily_pairs(males, females, day=1)
        for m, f in pairs:
            assert m in male_names
            assert f in female_names

    def test_past_pairs_updated(self):
        males, females = split_by_gender(PHASE1_PERSONAS)
        past_pairs: set[tuple[str, str]] = set()
        pairs = generate_daily_pairs(males, females, day=1, past_pairs=past_pairs)
        assert len(past_pairs) == len(pairs)

    def test_different_pairs_different_days(self):
        males, females = split_by_gender(PHASE1_PERSONAS)
        past_pairs: set[tuple[str, str]] = set()
        pairs_day1 = generate_daily_pairs(males, females, day=1, past_pairs=past_pairs)
        pairs_day2 = generate_daily_pairs(males, females, day=2, past_pairs=past_pairs)
        # With 2 males x 3 females = 6 possible pairs, and 2 pairs/day,
        # day 1 and day 2 should have different pairings
        assert set(map(tuple, pairs_day1)) != set(map(tuple, pairs_day2))

    def test_deterministic_with_rng(self):
        males, females = split_by_gender(PHASE1_PERSONAS)
        pairs1 = generate_daily_pairs(males, females, day=1, rng=random.Random(42))
        pairs2 = generate_daily_pairs(males, females, day=1, rng=random.Random(42))
        assert pairs1 == pairs2

    def test_equal_sized_groups(self):
        """Test with equal number of males and females."""
        males = [
            Persona(name=f"M{i}", gender="male", initial_cash=100, goal="", backstory="")
            for i in range(5)
        ]
        females = [
            Persona(name=f"F{i}", gender="female", initial_cash=100, goal="", backstory="")
            for i in range(5)
        ]
        pairs = generate_daily_pairs(males, females, day=1)
        assert len(pairs) == 5
