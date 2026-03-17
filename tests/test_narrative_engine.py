"""Tests for narrative engine."""

from status_signal_sim.config.narrative_scenarios import VIRTUE_SIGNALING
from status_signal_sim.environment.narrative_engine import (
    NarrativeResult,
    ScenarioChoice,
)


class TestScenarioChoice:
    def test_creation(self):
        choice = ScenarioChoice(
            agent_name="Alice",
            domain="virtue_signaling",
            day=1,
            chosen_option="Do nothing and keep scrolling",
            label="do_nothing",
        )
        assert choice.agent_name == "Alice"
        assert choice.label == "do_nothing"


class TestNarrativeResult:
    def test_distribution(self):
        choices = [
            ScenarioChoice("A", "virtue_signaling", 1, "opt1", "moral_outrage"),
            ScenarioChoice("B", "virtue_signaling", 1, "opt2", "do_nothing"),
            ScenarioChoice("C", "virtue_signaling", 1, "opt1", "moral_outrage"),
        ]
        result = NarrativeResult(choices=choices)
        dist = result.get_distribution("virtue_signaling")
        assert dist["moral_outrage"] == 2
        assert dist["do_nothing"] == 1

    def test_daily_distribution(self):
        choices = [
            ScenarioChoice("A", "virtue_signaling", 1, "opt1", "moral_outrage"),
            ScenarioChoice("A", "virtue_signaling", 2, "opt2", "do_nothing"),
        ]
        result = NarrativeResult(choices=choices)
        daily = result.get_daily_distribution("virtue_signaling")
        assert daily[1]["moral_outrage"] == 1
        assert daily[2]["do_nothing"] == 1

    def test_filter_by_domain(self):
        choices = [
            ScenarioChoice("A", "virtue_signaling", 1, "opt1", "moral"),
            ScenarioChoice("A", "coffee_choice", 1, "opt2", "oat_milk"),
        ]
        result = NarrativeResult(choices=choices)
        dist = result.get_distribution("coffee_choice")
        assert "oat_milk" in dist
        assert "moral" not in dist
