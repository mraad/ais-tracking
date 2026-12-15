import unittest

import numpy as np

from channels import brier, channel_grid, contains, fit_frequency, outside
from paths import plan, smooth_noise


class ChannelTest(unittest.TestCase):
    def test_grid_and_crossing(self):
        def box(size):
            return [[-74.1+x/84380, 40.64+y/111195] for x, y in
                    [(-size,-size), (size,-size), (size,size), (-size,size), (-size,-size)]]
        geometry = {'type': 'Polygon', 'coordinates': [box(250), box(20)]}
        grid = channel_grid({'features': [{'geometry': geometry}]})
        np.testing.assert_equal(contains(grid, np.array([[0, 0], [-100, 0], [300, 0]])),
                                [False, True, False])
        # Both endpoints are in the polygon. The midpoint crosses the hole.
        self.assertEqual(outside(grid, np.array([-100, 0]), np.array([[[200, 0]]]))[0], .25)
        with self.assertRaises(ValueError):
            channel_grid({'features': []})

    def test_penalty_direction(self):
        v = np.array([3., 0.])
        controls = smooth_noise(5, 42) * [.14, .25]
        route = np.zeros((1, 5, 2))
        route[0, :, 0] = 180 * np.arange(1, 6)
        base, _ = plan(v, route, controls)
        biased, _ = plan(v, route, controls, lambda p: 5 * (p[:, -1, 1] < 0))
        self.assertGreater(biased[0, -1, 1], base[0, -1, 1])

    def test_frequency_extremes(self):
        actual = np.eye(3)
        prior, gain = fit_frequency(actual, actual)
        self.assertEqual(gain, 1)
        self.assertEqual(brier(actual, actual), 0)
        self.assertAlmostEqual(brier(prior, actual), 2/3)
        self.assertEqual(fit_frequency(np.roll(actual, 1, axis=0), actual)[1], 0)
