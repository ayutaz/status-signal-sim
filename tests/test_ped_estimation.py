"""Tests for PED estimation."""

import numpy as np

from status_signal_sim.analysis.ped_estimation import (
    PEDResult,
    aggregate_ped,
    estimate_ped_single,
)


class TestPEDEstimation:
    def test_empty_data(self):
        results = estimate_ped_single([], [], seed=1, condition="social_life")
        # Should return results for each category (with NaN)
        assert len(results) == 5  # 5 PED categories
        for r in results:
            assert np.isnan(r.beta)

    def test_insufficient_data(self):
        # Only 1 trade, not enough for regression
        trade_data = [
            {"transaction_occurred": True, "good_id": "Street Taco", "day": 1, "round": 1},
        ]
        price_data = [
            {"global_round": 1, "Street Taco": 8.0},
        ]
        results = estimate_ped_single(trade_data, price_data, seed=1, condition="social_life")
        food_result = [r for r in results if r.category == "Food"][0]
        # Need at least 3 data points
        assert np.isnan(food_result.beta) or food_result.n_obs < 3


class TestAggregation:
    def test_aggregate_single_seed(self):
        results = [
            PEDResult(category="Food", seed=1, condition="social_life",
                      beta=-2.0, intercept=1.0, r_squared=0.8,
                      p_value=0.01, std_err=0.5, n_obs=10),
        ]
        agg = aggregate_ped(results)
        assert len(agg) == 1
        assert agg[0].mean_beta == -2.0

    def test_aggregate_multiple_seeds(self):
        results = [
            PEDResult(category="Food", seed=1, condition="social_life",
                      beta=-2.0, intercept=1.0, r_squared=0.8,
                      p_value=0.01, std_err=0.5, n_obs=10),
            PEDResult(category="Food", seed=2, condition="social_life",
                      beta=-4.0, intercept=1.0, r_squared=0.8,
                      p_value=0.01, std_err=0.5, n_obs=10),
        ]
        agg = aggregate_ped(results)
        assert len(agg) == 1
        assert agg[0].mean_beta == -3.0  # mean of -2 and -4
        assert agg[0].n_seeds == 2
