import unittest

import numpy as np

from motion_trial import START, scene, scores
from tracking import innovations


class TrackingTests(unittest.TestCase):
    def test_irregular_constant_velocity(self):
        t = np.array([0., 2., 5., 25.])
        xy = np.column_stack((2 * t + 1, -t))
        pred, sd, z = innovations(t, xy, 1, 0.01)
        np.testing.assert_allclose(pred, xy[2:])
        np.testing.assert_array_equal(z, 0)
        self.assertGreater(sd[1], sd[0])
        self.assertEqual(len(z), 2)

    def test_bad_input(self):
        for t in ([0, 1, 1], [0, 2, 1], [0, 1, np.nan]):
            with self.assertRaises(ValueError):
                innovations(t, np.ones((3, 2)), 1, 0)

    def test_forecast_uses_only_history(self):
        xy = np.random.default_rng(51).normal(size=(8, 2))
        pred, sd, z = innovations(range(8), xy, 1, 0.01)
        xy[-1] += 20
        after, scale, changed = innovations(range(8), xy, 1, 0.01)
        np.testing.assert_array_equal(pred, after)
        np.testing.assert_array_equal(sd, scale)
        np.testing.assert_array_equal(z[:-1], changed[:-1])
        self.assertGreater(changed[-1, 0], z[-1, 0])

    def test_common_motion_cancels_both_signal_and_bias(self):
        noise = np.random.default_rng(52).normal(0, 5, (5, 40, 2))
        steady = scores(*scene(noise, "steady"))
        for case in ("shared_bias", "group_turn"):
            other = scores(*scene(noise, case))
            np.testing.assert_allclose(steady[:, -1], other[:, -1], atol=1e-12)
            np.testing.assert_array_equal(steady[:START-2], other[:START-2])
            self.assertFalse(np.allclose(steady[:, 2], other[:, 2]))
