import unittest

import numpy as np

from field import follow_up, peer_errors, spatial
from harbor import segments


class FieldTest(unittest.TestCase):
    def test_day_filter(self):
        rows = [['123456789', f'2023-01-02T00:{i:02}:00', '40.6', str(-74.2 + i*.001)]
                + [''] * 6 + ['70'] for i in range(30)]
        self.assertFalse(list(segments(rows)))
        self.assertEqual(len(list(segments(rows, day=2))), 1)

    def test_follow_up(self):
        t = np.arange(5)
        for path, expected in [([0, 1, 3, 5, 7], [1, 0, 0, 0]),
                               ([0, 1, 3, 3, 4], [0, 1, 0, 0]),
                               ([0, 1, 3, 3, 7], [0, 0, 1, 0])]:
            xy = np.column_stack((path, t))
            np.testing.assert_equal(follow_up(t, xy, np.ones(3)), expected)
        np.testing.assert_equal(follow_up(t, xy, np.array([0, 0, .6])), [0, 0, 0, 1])

    def test_peer_time_and_direction(self):
        def track(times, speed=3):
            n = len(times)
            return (0, np.array(times), np.zeros((n, 2)), np.tile([speed, 0], (n, 1)),
                    np.ones((n, 2)))
        a = track([100, 180, 400])
        b = track([120])
        self.assertEqual(len(peer_errors([a])), 0)
        self.assertEqual(len(peer_errors([a, b])), 2)
        self.assertEqual(len(peer_errors([a, track([120], -3)])), 0)
        self.assertEqual(len(peer_errors([a], [b])), 3)

    def test_spatial_support(self):
        cells = [(0, 0)] * 20 + [(1, 0)] * 20
        flags = [np.ones(10, bool), np.ones(10, bool), np.ones(20, bool)]
        stats, high, result = spatial(cells, flags)
        self.assertEqual(stats[(1, 0)], (20, 1, 20))
        self.assertEqual(high, [(0, 0)])
        self.assertIn('p=1.000', result)
        self.assertEqual(spatial(cells, flags, [(1, 0)])[1], [])
