import unittest

import numpy as np

from development import onsets, paths
from rolling import AGES, START, WINDOW, rolling_scores, vessel_errors
from rolling_events import compare, eligible, metrics
from tracking import breaks, innovations


class RollingTest(unittest.TestCase):
    def setUp(self):
        self.y = np.random.default_rng(40).normal(0, 5, (1, AGES[-1]+WINDOW, 8))

    def test_each_rolling_score_matches_sequential_replay(self):
        y = self.y[:, :START+WINDOW, :1]
        actual = rolling_scores(y)[0]
        for i in range(WINDOW+1):
            xy = np.column_stack((np.zeros(START), y[0, i:i+START, 0]))
            _, _, z = innovations(np.arange(START)*10, xy, 5, .002)
            self.assertAlmostEqual(actual[i], breaks(z[:, 1])[-1])

    def test_bounded_history_and_no_future_data(self):
        y = self.y[:, :START+WINDOW]
        changed = y.copy()
        changed[:, 0] += 40
        changed[:, -1] += 40
        np.testing.assert_array_equal(rolling_scores(y)[:, 1:-1],
                                      rolling_scores(changed)[:, 1:-1])

    def test_window_boundaries_keep_preceding_decision(self):
        continuous = rolling_scores(self.y)
        full = paths(vessel_errors(self.y)[0]).T
        for age in AGES:
            a, b = compare(self.y, age, .08, .08)
            np.testing.assert_array_equal(a, onsets(continuous, .08)[:, age-START:age-START+WINDOW])
            np.testing.assert_array_equal(b, onsets(full, .08)[:, age-3:age-3+WINDOW])

    def test_require_both_quiet_passes_at_same_age(self):
        rows = [dict(age=a, method=m, rate=r, passed='1', threshold=.6)
                for a, m, r in [(30, 'rolling', .11), (30, 'full', .09),
                                (42, 'full', .12), (42, 'rolling', .1), (54, 'full', .1)]]
        self.assertEqual(list(eligible(rows)), [(30, .6, .6)])

    def test_paired_difference_and_penalty(self):
        up = np.zeros((2, 4, 6), bool)
        up[0, :3, 1] = True
        up[1, 2:, 0] = True
        stats = metrics(up, np.random.default_rng(1))
        self.assertEqual(stats[:5], [3, 1, 75, 22.5, 10])
        self.assertEqual(stats[10:13], [2, 1, 25])
