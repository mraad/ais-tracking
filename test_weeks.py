import unittest

import numpy as np

try:
    import weeks
except ModuleNotFoundError as error:
    if error.name != 'sliced_transport':
        raise
    raise unittest.SkipTest('PST is not installed') from error


class WeeksTest(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(0)
        start = rng.uniform(-5000, 5000, (40, 1, 2))
        self.ids = np.repeat(np.arange(20), 2)
        self.paths = start + np.arange(36)[:, None] * rng.uniform(-200, 200, (40, 1, 2))

    def test_reversed_tracks_keep_their_positions_but_not_their_order(self):
        turned = weeks.reverse(self.ids, self.paths, 1, np.random.default_rng(0))
        self.assertTrue(np.all(turned[:, -1, 1] <= turned[:, 0, 1]))
        for name, same in (('sliced, positions', True), ('grid', False), ('sliced, unraveled tracks', False)):
            d2 = weeks.squared(weeks.METHODS[name]([self.paths, turned]))[0, 1]
            if name == 'grid':  # the last position has no course, so the grid leaves it out
                self.assertLess(d2, .01)
            else:
                self.assertEqual(d2 < 1e-3, same)

    def test_shift_moves_to_the_right_of_the_course(self):
        north = np.column_stack((np.zeros(36), np.arange(36.)))[None]
        np.testing.assert_allclose(weeks.shift(north, 50) - north, np.broadcast_to([50, 0], north.shape))
        still = np.zeros((1, 36, 2))
        np.testing.assert_array_equal(weeks.shift(still, 50), still)

    def test_thin_removes_only_northern_tracks(self):
        left = weeks.thin(self.ids, self.paths, 1, 0, np.random.default_rng(0))
        self.assertEqual(len(left), np.sum(self.paths[:, :, 1].mean(axis=1) <= 0))

    def test_p_value(self):
        signs = weeks.halves(6)
        self.assertEqual(len(signs), 20)
        group = np.repeat([1, -1], 3)
        apart = weeks.squared(np.array([[0.], [1], [2], [10], [11], [12]]))
        self.assertAlmostEqual(weeks.p_value(apart, signs, group), 2/20)
        self.assertEqual(weeks.p_value(np.zeros((6, 6)), signs, group), 1)


if __name__ == '__main__':
    unittest.main()
