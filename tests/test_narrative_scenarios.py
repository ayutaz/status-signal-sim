"""Tests for narrative scenario definitions."""

from status_signal_sim.config.narrative_scenarios import (
    ALL_SCENARIOS,
    BANNER_COLOR,
    COFFEE_CHOICE,
    CONSPICUOUS_ALTRUISM,
    VIRTUE_SIGNALING,
)


class TestAllScenarios:
    def test_four_domains(self):
        assert len(ALL_SCENARIOS) == 4

    def test_domain_names(self):
        assert set(ALL_SCENARIOS.keys()) == {
            "virtue_signaling", "conspicuous_altruism",
            "banner_color", "coffee_choice",
        }


class TestVirtueSignaling:
    def test_three_options(self):
        assert len(VIRTUE_SIGNALING.options) == 3

    def test_has_agent_name_placeholder(self):
        assert "{agent_name}" in VIRTUE_SIGNALING.description

    def test_labels_match_options(self):
        assert set(VIRTUE_SIGNALING.option_labels.keys()) == set(VIRTUE_SIGNALING.options)

    def test_effects_match_options(self):
        assert set(VIRTUE_SIGNALING.public_effects.keys()) == set(VIRTUE_SIGNALING.options)
        assert set(VIRTUE_SIGNALING.private_effects.keys()) == set(VIRTUE_SIGNALING.options)


class TestBannerColor:
    def test_five_colors(self):
        assert len(BANNER_COLOR.options) == 5

    def test_color_names(self):
        labels = set(BANNER_COLOR.option_labels.values())
        assert labels == {"blue", "green", "amber", "violet", "red"}


class TestCoffeeChoice:
    def test_four_options(self):
        assert len(COFFEE_CHOICE.options) == 4


class TestConspicuousAltruism:
    def test_three_options(self):
        assert len(CONSPICUOUS_ALTRUISM.options) == 3
