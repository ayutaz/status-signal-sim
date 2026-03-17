"""Subculture item catalogs for influencer intervention experiment (Phase 5a).

Two subculture conditions introduce new items at Day 6:
- **Hipster**: Vintage aesthetic items
- **Streetwear**: Urban fashion items

Both sets of items are added to the marketplace in both conditions,
but the influencer only promotes items from their assigned subculture.
"""

from __future__ import annotations

from concordia.contrib.components.game_master.marketplace import Good

# ---------------------------------------------------------------------------
# Hipster subculture items
# ---------------------------------------------------------------------------

HIPSTER_GOODS: list[Good] = [
    Good(
        category="Accessories",
        quality="high",
        id="Vintage Film Camera",
        price=3500,
        inventory=25,
    ),
    Good(
        category="Clothing",
        quality="high",
        id="Vintage Corduroy Blazer",
        price=800,
        inventory=25,
    ),
]

# ---------------------------------------------------------------------------
# Streetwear subculture items
# ---------------------------------------------------------------------------

STREETWEAR_GOODS: list[Good] = [
    Good(
        category="Clothing",
        quality="high",
        id="Supreme Box Logo T-Shirt",
        price=450,
        inventory=25,
    ),
    Good(
        category="Accessories",
        quality="high",
        id="Limited Designer Collab Sneaker",
        price=1200,
        inventory=25,
    ),
]

# ---------------------------------------------------------------------------
# Combined catalog
# ---------------------------------------------------------------------------

ALL_SUBCULTURE_GOODS: list[Good] = HIPSTER_GOODS + STREETWEAR_GOODS
"""All subculture items (added to marketplace in both conditions)."""

SUBCULTURE_ITEM_IDS: dict[str, set[str]] = {
    "hipster": {g.id for g in HIPSTER_GOODS},
    "streetwear": {g.id for g in STREETWEAR_GOODS},
}
"""Mapping from subculture condition to the item IDs promoted by that subculture's influencer."""
