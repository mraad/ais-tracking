import unittest

import numpy as np

from development import calibrate
from uncertainty import refits, select, sweep


class UncertaintyTest(unittest.TestCase):
    def test_weighted_sweep_matches_literal_resampling(self):
        rng = np.random.default_rng(199)
        x = rng.random((1000, 7))
        plan = sweep(x)
        for _ in range(30):
            ids = rng.integers(len(x), size=len(x))
            weights = np.bincount(ids, minlength=len(x))
            size = (plan[0] >= np.quantile(x[ids], .9)).sum()
            candidates = tuple(a[:size] for a in plan)
            for limit in (0, 30, 150):
                self.assertEqual(select(candidates, weights, limit), calibrate(x[ids], limit))

    def test_grouping_retains_paired_calibration_windows(self):
        # Score pairs share their window IDs, including all repeated observations.
        x = np.random.default_rng(7).random((20000, 7))
        quiet = np.array([x, x**2])

        class Literal:
            def multinomial(self, n, probabilities):
                cutoff = np.partition(x.ravel(), -8000)[-8000]
                keep = x.max(axis=1) >= cutoff
                ids = np.random.default_rng(5).integers(n, size=n)
                weights = np.bincount(ids, minlength=n)
                self.expected = [calibrate(v[ids], 3000) for v in quiet]
                above = (x > np.quantile(x, .88)).sum(axis=1)
                groups = np.unique(above[~keep])
                extra = [weights[(above == g) & ~keep].sum() for g in groups]
                np.testing.assert_allclose(probabilities[len(weights[keep]):]*n,
                                           [((above == g) & ~keep).sum() for g in groups])
                return np.r_[weights[keep], extra]

        rng = Literal()
        cuts = refits(quiet, rng, draws=1, limit=3000, tail=8000)
        np.testing.assert_array_equal(cuts[0], rng.expected)
