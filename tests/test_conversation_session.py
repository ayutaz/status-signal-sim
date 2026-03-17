"""Tests for conversation session module."""

from status_signal_sim.environment.conversation_session import (
    ConversationResult,
    DEFAULT_N_TURNS,
)


class TestConversationResult:
    """Tests for ConversationResult dataclass."""

    def test_creation(self):
        result = ConversationResult(
            agent_a_name="Alice",
            agent_b_name="Bob",
            n_turns=80,
            log=[],
        )
        assert result.agent_a_name == "Alice"
        assert result.agent_b_name == "Bob"
        assert result.n_turns == 80
        assert result.log == []

    def test_default_n_turns(self):
        assert DEFAULT_N_TURNS == 80
