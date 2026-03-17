"""Tests for visual observation module."""

import random

from concordia.contrib.components.game_master.marketplace import MarketplaceAgent

from status_signal_sim.components.visual_observation import (
    _ITEM_CATEGORY,
    _fallback_premise,
    pick_visible_item,
)


class TestPickVisibleItem:
    """Tests for pick_visible_item."""

    def test_returns_item_from_clothing_or_accessories(self):
        agent = MarketplaceAgent(
            name="Test",
            role="consumer",
            cash=1000,
            inventory={"Armani Suit": 1, "Rolex Watch": 1, "Street Taco": 5},
            queue=[],
        )
        rng = random.Random(42)
        item = pick_visible_item(agent, rng)
        assert item in ("Armani Suit", "Rolex Watch")

    def test_returns_none_when_no_visible_items(self):
        agent = MarketplaceAgent(
            name="Test",
            role="consumer",
            cash=1000,
            inventory={"Street Taco": 5, "USB Power Bank": 1},
            queue=[],
        )
        item = pick_visible_item(agent)
        assert item is None

    def test_returns_none_when_inventory_empty(self):
        agent = MarketplaceAgent(
            name="Test",
            role="consumer",
            cash=1000,
            inventory={},
            queue=[],
        )
        item = pick_visible_item(agent)
        assert item is None

    def test_ignores_zero_quantity_items(self):
        agent = MarketplaceAgent(
            name="Test",
            role="consumer",
            cash=1000,
            inventory={"Rolex Watch": 0, "Basic T-Shirt": 1},
            queue=[],
        )
        item = pick_visible_item(agent)
        assert item == "Basic T-Shirt"

    def test_deterministic_with_seeded_rng(self):
        agent = MarketplaceAgent(
            name="Test",
            role="consumer",
            cash=1000,
            inventory={"Armani Suit": 1, "Rolex Watch": 1, "Longchamp Bag": 1},
            queue=[],
        )
        item1 = pick_visible_item(agent, random.Random(42))
        item2 = pick_visible_item(agent, random.Random(42))
        assert item1 == item2


class TestFallbackPremise:
    """Tests for _fallback_premise."""

    def test_includes_agent_names(self):
        result = _fallback_premise("Alice", "Bob", "Rolex Watch", 3)
        assert "Alice" in result
        assert "Bob" in result

    def test_includes_item_when_provided(self):
        result = _fallback_premise("Alice", "Bob", "Rolex Watch", 3)
        assert "Rolex Watch" in result

    def test_no_item_mention_when_none(self):
        result = _fallback_premise("Alice", "Bob", None, 3)
        assert "wearing" not in result

    def test_includes_day(self):
        result = _fallback_premise("Alice", "Bob", None, 5)
        assert "Day 5" in result


class TestItemCategory:
    """Tests for the item category mapping."""

    def test_clothing_items_present(self):
        assert "Basic T-Shirt" in _ITEM_CATEGORY
        assert "Designer Jeans" in _ITEM_CATEGORY
        assert "Armani Suit" in _ITEM_CATEGORY

    def test_accessories_items_present(self):
        assert "Beanie Baby" in _ITEM_CATEGORY
        assert "Longchamp Bag" in _ITEM_CATEGORY
        assert "Rolex Watch" in _ITEM_CATEGORY

    def test_food_items_not_present(self):
        assert "Street Taco" not in _ITEM_CATEGORY
        assert "Restaurant Dinner" not in _ITEM_CATEGORY

    def test_gadget_items_not_present(self):
        assert "USB Power Bank" not in _ITEM_CATEGORY
        assert "Macbook Laptop" not in _ITEM_CATEGORY
