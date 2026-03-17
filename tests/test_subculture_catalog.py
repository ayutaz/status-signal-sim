"""Tests for subculture catalog."""

from status_signal_sim.config.subculture_catalog import (
    ALL_SUBCULTURE_GOODS,
    HIPSTER_GOODS,
    STREETWEAR_GOODS,
    SUBCULTURE_ITEM_IDS,
)


class TestSubcultureCatalog:
    def test_hipster_count(self):
        assert len(HIPSTER_GOODS) == 2

    def test_streetwear_count(self):
        assert len(STREETWEAR_GOODS) == 2

    def test_all_combined(self):
        assert len(ALL_SUBCULTURE_GOODS) == 4

    def test_hipster_items(self):
        ids = {g.id for g in HIPSTER_GOODS}
        assert "Vintage Film Camera" in ids
        assert "Vintage Corduroy Blazer" in ids

    def test_streetwear_items(self):
        ids = {g.id for g in STREETWEAR_GOODS}
        assert "Supreme Box Logo T-Shirt" in ids
        assert "Limited Designer Collab Sneaker" in ids

    def test_subculture_item_ids_mapping(self):
        assert "hipster" in SUBCULTURE_ITEM_IDS
        assert "streetwear" in SUBCULTURE_ITEM_IDS
        assert "Vintage Film Camera" in SUBCULTURE_ITEM_IDS["hipster"]
        assert "Supreme Box Logo T-Shirt" in SUBCULTURE_ITEM_IDS["streetwear"]

    def test_all_high_quality(self):
        for g in ALL_SUBCULTURE_GOODS:
            assert g.quality == "high"
