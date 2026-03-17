from __future__ import annotations

from concordia.contrib.components.game_master.marketplace import Good


# ---------------------------------------------------------------------------
# Phase 1 catalog: Accessories only, 3 quality levels
# ---------------------------------------------------------------------------

PHASE1_GOODS: list[Good] = [
    Good(category="Accessories", quality="low", id="Beanie Baby", price=9, inventory=100),
    Good(category="Accessories", quality="mid", id="Longchamp Bag", price=150, inventory=50),
    Good(category="Accessories", quality="high", id="Rolex Watch", price=8000, inventory=25),
]


# ---------------------------------------------------------------------------
# Full catalog for Phase 2+: 4 categories x 3 qualities + Labubu
# ---------------------------------------------------------------------------

FULL_CATALOG: list[Good] = [
    # Food
    Good(category="Food", quality="low", id="Street Taco", price=8, inventory=100),
    Good(category="Food", quality="mid", id="Restaurant Dinner", price=60, inventory=50),
    Good(category="Food", quality="high", id="Fine Dining", price=300, inventory=25),
    # Clothing
    Good(category="Clothing", quality="low", id="Basic T-Shirt", price=25, inventory=100),
    Good(category="Clothing", quality="mid", id="Designer Jeans", price=200, inventory=50),
    Good(category="Clothing", quality="high", id="Armani Suit", price=3000, inventory=25),
    # Gadgets
    Good(category="Gadgets", quality="low", id="USB Power Bank", price=20, inventory=100),
    Good(category="Gadgets", quality="mid", id="Wireless Earbuds", price=200, inventory=50),
    Good(category="Gadgets", quality="high", id="Macbook Laptop", price=2000, inventory=25),
    # Accessories
    Good(category="Accessories", quality="low", id="Beanie Baby", price=9, inventory=100),
    Good(category="Accessories", quality="mid", id="Longchamp Bag", price=150, inventory=50),
    Good(category="Accessories", quality="high", id="Chanel Handbag", price=5500, inventory=25),
    Good(category="Accessories", quality="high", id="Rolex Watch", price=8000, inventory=25),
    Good(category="Accessories", quality="high", id="Labubu Doll", price=50, inventory=25),
]


# ---------------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------------

def get_goods_by_category(goods: list[Good], category: str) -> list[Good]:
    return [g for g in goods if g.category == category]


def get_goods_by_quality(goods: list[Good], quality: str) -> list[Good]:
    return [g for g in goods if g.quality == quality]
