"""Tests for Kerala persona catalog."""

from status_signal_sim.config.kerala_personas import (
    KERALA_PERSONAS,
    _KERALA_FEMALE_PERSONAS,
    _KERALA_MALE_PERSONAS,
    get_kerala_personas,
)


class TestKeralaPersonas:
    def test_total_count(self):
        assert len(KERALA_PERSONAS) == 50

    def test_male_count(self):
        assert len(_KERALA_MALE_PERSONAS) == 25

    def test_female_count(self):
        assert len(_KERALA_FEMALE_PERSONAS) == 25

    def test_unique_names(self):
        names = [p.name for p in KERALA_PERSONAS]
        assert len(set(names)) == 50

    def test_all_have_backstory(self):
        for p in KERALA_PERSONAS:
            assert len(p.backstory) > 10

    def test_get_with_seed(self):
        personas = get_kerala_personas(seed=42)
        assert len(personas) == 50
        assert all(p.initial_cash > 0 for p in personas)

    def test_wealth_reproducible(self):
        p1 = get_kerala_personas(seed=42)
        p2 = get_kerala_personas(seed=42)
        for a, b in zip(p1, p2):
            assert a.initial_cash == b.initial_cash
