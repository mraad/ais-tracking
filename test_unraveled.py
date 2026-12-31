import unittest

import numpy as np

try:
    import unraveled
except ModuleNotFoundError as error:
    if error.name != 'sliced_transport':
        raise
    raise unittest.SkipTest('PST is not installed') from error


class UnraveledTest(unittest.TestCase):
    def table(self, times, xy):
        a = np.zeros((len(times), 10))
        a[:, 0], a[:, 2:4], a[:, 6] = times, xy, 1
        return a

    def test_only_order_separates_opposite_directions(self):
        track = np.column_stack((np.linspace(0, 9000, 21), np.zeros(21)))
        f = unraveled.features(np.stack([track, track[::-1]]))
        distance = {name: np.linalg.norm(v[0] - v[1]) for name, v in f.items()}
        self.assertAlmostEqual(distance['sliced, no order'], 0, places=6)
        self.assertGreater(distance['sliced, lifted by time'], 1000)
        self.assertGreater(distance['sliced, lifted by distance'], 1000)

    def test_windows_need_motion_and_no_long_gap(self):
        t = np.arange(0, 3000, 60.)
        moving = np.column_stack((5*t, 0*t))
        (_, path), *rest = unraveled.windows(self.table(t, moving))
        self.assertEqual(len(rest), 1)
        np.testing.assert_allclose(path[:, 0], 300*np.arange(36))
        self.assertEqual(list(unraveled.windows(self.table(t, 0*moving))), [])
        gap = (t < 1000) | (t > 1300)
        self.assertEqual(list(unraveled.windows(self.table(t[gap], moving[gap]))), [])

    def test_later_positions_do_not_change_the_features(self):
        paths = np.random.default_rng(0).normal(size=(3, 36, 2))
        other = paths.copy()
        other[:, unraveled.PAST+1:] += 100
        for a, b in zip(*(unraveled.features(p[:, :unraveled.PAST+1]).values() for p in (paths, other))):
            np.testing.assert_array_equal(a, b)


if __name__ == '__main__':
    unittest.main()
