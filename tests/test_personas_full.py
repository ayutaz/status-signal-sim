"""Tests for full persona catalog."""

from status_signal_sim.config.personas_full import (
    FULL_PERSONAS,
    _FEMALE_PERSONAS,
    _MALE_PERSONAS,
    get_full_personas,
)


class TestFullPersonas:
    def test_total_count(self):
        assert len(FULL_PERSONAS) == 50

    def test_male_count(self):
        assert len(_MALE_PERSONAS) == 25

    def test_female_count(self):
        assert len(_FEMALE_PERSONAS) == 25

    def test_all_genders_correct(self):
        for p in _MALE_PERSONAS:
            assert p.gender == "male", f"{p.name} has wrong gender"
        for p in _FEMALE_PERSONAS:
            assert p.gender == "female", f"{p.name} has wrong gender"

    def test_unique_names(self):
        names = [p.name for p in FULL_PERSONAS]
        assert len(set(names)) == 50

    def test_initial_cash_placeholder(self):
        for p in FULL_PERSONAS:
            assert p.initial_cash == 0.0

    def test_get_full_personas_without_seed(self):
        personas = get_full_personas()
        assert len(personas) == 50
        assert all(p.initial_cash == 0.0 for p in personas)

    def test_get_full_personas_with_seed(self):
        personas = get_full_personas(seed=42)
        assert len(personas) == 50
        assert all(p.initial_cash > 0 for p in personas)

    def test_wealth_reproducible(self):
        p1 = get_full_personas(seed=42)
        p2 = get_full_personas(seed=42)
        for a, b in zip(p1, p2):
            assert a.initial_cash == b.initial_cash

    def test_all_have_backstory(self):
        for p in FULL_PERSONAS:
            assert len(p.backstory) > 10

    def test_all_have_goal(self):
        for p in FULL_PERSONAS:
            assert len(p.goal) > 10
