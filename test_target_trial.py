import unittest

import numpy as np

from target_trial import FITS, detectors, support
from target_check import interval
from correlation_trial import batches


class AttributionTest(unittest.TestCase):
    def test_signed_sums_and_ties(self):
        z = np.zeros((3, 9, 4))
        z[0, -3:] = [[-2, 2, 1, 0], [-1, -2, 0, 0], [0, 0, 0, 1]]
        z[1:, -1] = [[2, 1, 1, -4], [2, 1, 1, 4]]
        np.testing.assert_array_equal(support(z)[:, -1], [True, False, False, True])
        np.testing.assert_array_equal(support(z), support(-z))

    def test_gate_and_future_independence(self):
        z = next(batches('vessel', 91, 15, .5))
        c, f, g = detectors(z, 1)
        for i in range(7):
            recent = z[:, i-9:][:, :3].sum(axis=1)
            mask = abs(recent[0]) > abs(recent[1:].mean(axis=0))
            np.testing.assert_array_equal(g[:, i], np.where(mask, f[:, i], c[:, i]))
        z[:, -1] += 4
        np.testing.assert_array_equal(g[:, :-1], detectors(z, 1)[2][:, :-1])

    def test_paired_resampling_preserves_episode_unit(self):
        rng = np.random.default_rng(2)
        np.testing.assert_allclose(interval(np.full(10, FITS), rng), [100]*3)
        np.testing.assert_allclose(interval(np.zeros(10), rng), [0]*3)
        self.assertAlmostEqual(interval(np.array([FITS, 0, -FITS, FITS]), rng)[0], 25)
