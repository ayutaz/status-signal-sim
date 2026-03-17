"""Tests for reflection module."""

from status_signal_sim.components.reflection import (
    _fallback_reflection,
    generate_reflection,
)


class TestFallbackReflection:
    """Tests for _fallback_reflection."""

    def test_includes_agent_name(self):
        result = _fallback_reflection("Alice", "Bob", 3)
        assert "Alice" in result

    def test_includes_partner_name(self):
        result = _fallback_reflection("Alice", "Bob", 3)
        assert "Bob" in result

    def test_includes_day(self):
        result = _fallback_reflection("Alice", "Bob", 5)
        assert "Day 5" in result


class TestGenerateReflection:
    """Tests for generate_reflection with NoLanguageModel (returns empty)."""

    def test_dry_run_returns_fallback(self):
        from concordia.language_model.no_language_model import NoLanguageModel

        model = NoLanguageModel()
        result = generate_reflection(model, "Alice", "Bob", 3)
        # NoLanguageModel returns empty string, so fallback is used
        assert "Alice" in result
        assert "Bob" in result
