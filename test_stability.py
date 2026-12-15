import unittest
from unittest.mock import patch

import numpy as np

from development import errors, onsets, paths
from stability import AGES, START, WINDOW, calibration, contrasts, report, vessel_errors, window


class StabilityTest(unittest.TestCase):
    def setUp(self):
        self.y = np.random.default_rng(7).normal(0, 5, (1, AGES[-1]+WINDOW, 12))

    def test_restart_matches_original_quiet_study(self):
        for age, (full, short, restart) in zip(AGES, contrasts(self.y), strict=True):
            noise = np.zeros((5, START+WINDOW, 12))
            noise[0] = self.y[0, age-START:age+WINDOW]/5
            original = paths(errors('vessel', noise, 'quiet')[0])[-WINDOW-1:].T
            np.testing.assert_allclose(restart, original)
            if age == START:
                np.testing.assert_array_equal(full, short)
                np.testing.assert_array_equal(full, restart)

    def test_motion_and_detector_start_separately(self):
        full, short, restart = list(contrasts(self.y))[1]
        self.assertFalse(np.allclose(full, short))
        self.assertFalse(np.allclose(short, restart))
        changed = self.y.copy()
        changed[:, AGES[1]-START-1] += 30
        _, later, replay = list(contrasts(changed))[1]
        np.testing.assert_array_equal(restart, replay)
        self.assertFalse(np.allclose(short, later))

    def test_later_reports_cannot_change_prior_window(self):
        changed = self.y.copy()
        changed[:, AGES[2]+WINDOW:] += 50
        np.testing.assert_array_equal(list(contrasts(changed))[:3], list(contrasts(self.y))[:3])

    def test_one_balanced_calibration_window_per_episode(self):
        with patch('stability.BATCH', 12), patch('stability.histories', return_value=[self.y]):
            mixed, late = calibration(0)
        score = paths(vessel_errors(self.y)[0])
        for i in range(12):
            np.testing.assert_array_equal(mixed[i], window(score, AGES[i % len(AGES)])[i])
        np.testing.assert_array_equal(late, window(score, AGES[-1]))

    def test_threshold_batch_counts_transitions_within_each_episode(self):
        x = np.array([[0., .6, 0., .9], [.9, .9, .9, .9], [.6, .1, .7, .8]])
        cuts = np.array([.5, .75])
        batched = onsets(x[None], cuts[:, None, None])
        np.testing.assert_array_equal(batched.sum(axis=2), [[2, 0, 1], [1, 0, 1]])
        for i, cut in enumerate(cuts):
            np.testing.assert_array_equal(batched[i], onsets(x, cut))

    def test_paired_intervals_and_tolerance(self):
        data = np.zeros((len(AGES), 3, 3, 4), int)
        data[:, 0] = [4400, 4400, 801, 801]
        data[:, 1] = [3599, 3599, -1, 1]
        data[:, 2] = [3600, 3600, 0, 0]
        rows = list(report(data, [.5, .6, .7]))
        self.assertEqual([rows[i][9] for i in [0, 3, 6]], [1, 0, 1])
        self.assertAlmostEqual(rows[0][11], rows[0][6]-rows[3][6])
        self.assertLess(rows[0][12], rows[0][11])
        self.assertGreater(rows[0][13], rows[0][11])
        self.assertEqual(rows[6][-4:], ['']*4)
