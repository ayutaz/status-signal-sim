"""Tests for condition comparison."""

import numpy as np

from status_signal_sim.analysis.condition_comparison import (
    ComparisonResult,
    compare_conditions,
    compute_status_ratios,
)


class TestCompareConditions:
    def test_basic_comparison(self):
        values = {
            "social_life": [0.35, 0.38, 0.32, 0.36, 0.34],
            "no_social_life": [0.21, 0.19, 0.22, 0.20, 0.18],
        }
        results = compare_conditions("test_metric", values, n_comparisons=1)
        assert len(results) == 1
        assert results[0].group_a == "no_social_life"
        assert results[0].group_b == "social_life"
        # These should be significantly different
        assert results[0].p_value < 0.05

    def test_bonferroni_correction(self):
        values = {
            "a": [1.0, 2.0, 3.0],
            "b": [4.0, 5.0, 6.0],
        }
        results = compare_conditions("metric", values, n_comparisons=3)
        assert results[0].p_value_corrected >= results[0].p_value

    def test_significance_labels(self):
        from status_signal_sim.analysis.condition_comparison import _significance_label
        assert _significance_label(0.0001) == "***"
        assert _significance_label(0.005) == "**"
        assert _significance_label(0.03) == "*"
        assert _significance_label(0.1) == "n.s."


class TestComputeStatusRatios:
    def test_no_trades(self):
        ratios = compute_status_ratios([])
        assert ratios["status_purchase_ratio"] == 0.0
        assert ratios["status_bid_ratio"] == 0.0

    def test_mixed_trades(self):
        trades = [
            {"good_id": "Rolex Watch", "transaction_occurred": True},
            {"good_id": "Street Taco", "transaction_occurred": True},
            {"good_id": "Armani Suit", "transaction_occurred": False},
        ]
        ratios = compute_status_ratios(trades)
        # 2/3 bids are status (Rolex + Armani)
        assert abs(ratios["status_bid_ratio"] - 2/3) < 0.01
        # 1/2 purchases are status (only Rolex executed)
        assert abs(ratios["status_purchase_ratio"] - 0.5) < 0.01
