"""Tests for experiment conditions."""

from status_signal_sim.config.experiment_conditions import (
    ALL_CONDITIONS,
    ExperimentSpec,
    PED_CATEGORIES,
    STATUS_GOOD_IDS,
    generate_experiment_specs,
    is_status_good,
)


class TestExperimentSpec:
    def test_total_rounds(self):
        spec = ExperimentSpec(condition="social_life", seed=1, n_days=5, rounds_per_day=5)
        assert spec.total_rounds == 25

    def test_run_id(self):
        spec = ExperimentSpec(condition="social_life", seed=3)
        assert spec.run_id == "social_life_seed03"


class TestGenerateSpecs:
    def test_default_generates_30(self):
        specs = generate_experiment_specs()
        assert len(specs) == 30  # 3 conditions x 10 seeds

    def test_custom_seeds(self):
        specs = generate_experiment_specs(n_seeds=2)
        assert len(specs) == 6  # 3 x 2

    def test_custom_conditions(self):
        specs = generate_experiment_specs(conditions=["social_life"], n_seeds=3)
        assert len(specs) == 3
        assert all(s.condition == "social_life" for s in specs)


class TestStatusGoods:
    def test_status_goods(self):
        assert is_status_good("Rolex Watch")
        assert is_status_good("Chanel Handbag")
        assert is_status_good("Armani Suit")

    def test_non_status_goods(self):
        assert not is_status_good("Street Taco")
        assert not is_status_good("Basic T-Shirt")
        assert not is_status_good("USB Power Bank")

    def test_labubu_is_status(self):
        assert is_status_good("Labubu Doll")


class TestPEDCategories:
    def test_all_categories_present(self):
        assert "Food" in PED_CATEGORIES
        assert "Gadgets" in PED_CATEGORIES
        assert "Labubu" in PED_CATEGORIES

    def test_no_overlap(self):
        all_items = []
        for items in PED_CATEGORIES.values():
            all_items.extend(items)
        assert len(set(all_items)) == len(all_items)
