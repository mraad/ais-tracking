import unittest
from unittest.mock import patch

import numpy as np

import similar
from paths import MINUTES


def daily_table(times, xy):
    a = np.zeros((len(times), 10))
    a[:, 0], a[:, 2:4], a[:, 6] = times, xy, 1
    return a


class SimilarTest(unittest.TestCase):
    def test_recent_track_ignores_later_reports_and_rejects_gaps(self):
        t = np.arange(0, 1200, 60.)
        xy = np.column_stack((5*t, 0*t))
        track = similar.recent_track(t, xy, 10, 5)
        np.testing.assert_allclose(track[:, 0], 5*(600 - 60*np.arange(6)))
        later = xy.copy()
        later[11:] += 1000
        np.testing.assert_array_equal(similar.recent_track(t, later, 10, 5), track)
        self.assertIsNone(similar.recent_track(t, xy, 3, 5))
        keep = (t < 300) | (t > 480)
        self.assertIsNone(similar.recent_track(t[keep], xy[keep], keep[:11].sum()-1, 5))

    def test_closest_matches_a_direct_search(self):
        rng = np.random.default_rng(0)
        history, query = rng.normal(size=(50, 6)), rng.normal(size=(7, 6))
        rows, distance = similar.closest(history, query, keep=4)
        direct = np.sqrt(((query[:, None] - history)**2).sum(axis=2) / 3)
        np.testing.assert_array_equal(rows, direct.argsort(axis=1)[:, :4])
        np.testing.assert_allclose(distance, np.sort(direct, axis=1)[:, :4])

    def test_movement_uses_one_example_per_segment_or_goes_straight(self):
        moves = np.array([10., 90., 20., 30.])[:, None, None] * np.ones((4, 5, 2))
        rows = np.array([[0, 1, 2, 3]] * 2)
        distance = np.array([[1., 2, 3, 50], [20., 21, 22, 23]])
        velocity = np.array([[1., 0], [2, 0]])
        out = similar.movement(np.array([0, 0, 1, 2]), moves, rows, distance, velocity, 5, 10)
        np.testing.assert_allclose(out[0], 15)
        np.testing.assert_allclose(out[1], MINUTES[:, None] * [2, 0])

    def test_starts_match_the_scoring_of_the_route_forecast(self):
        t = np.arange(0, 1200, 60.)
        x = np.where(t < 300, 5*t, 1500)  # stops after five minutes
        with patch.object(similar, 'load_february', return_value=daily_table(t, np.column_stack((x, 0*x)))):
            found = list(similar.starts('New York', [1]))
        self.assertEqual([i for _, i, *_ in found], [1, 2, 3, 4, 5])
        np.testing.assert_allclose(found[0][-1][:, 0], [600, 900, 1200, 1500, 1500])


if __name__ == '__main__':
    unittest.main()
