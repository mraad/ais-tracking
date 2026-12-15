import unittest
from unittest.mock import patch

import numpy as np

from model import Detector
from paths import MINUTES
from policy import eligible, experimental_release, interval_scores, load, load_history, predict, reliable, scales, support
from timed import heading_change
from tracking import breaks


class PolicyTest(unittest.TestCase):
    def test_history_sources_and_legacy_miami_year(self):
        with patch('policy.np.load') as read:
            load_history('Miami', 2)
            read.assert_called_once_with('output/study_miami_2.npy')
            load('Miami', 2023, 2)
            read.assert_called_with('output/study_miami_2.npy')
            load_history('New York', 2)
            read.assert_called_with('output/study_2020_2.npz')

    def test_clock_equivalence_and_gap(self):
        z = np.array([0., .5, 1., -3., 1., -2.])
        np.testing.assert_allclose(breaks(z, times=60*np.arange(6)), breaks(z))
        a, b = Detector(), Detector()
        for d in (a, b):
            d.update(0)
        self.assertGreater(a.update(1, seconds=120)[2], b.update(1, seconds=10)[2])
        with self.assertRaises(ValueError):
            breaks(z, times=[0, 10, 10, 40, 50, 60])

    def test_three_minute_boundary(self):
        times = [0, 10, 40, 70, 190]
        z = np.ones(5)
        d = Detector()
        for i, value in enumerate(z):
            d.update(value, seconds=times[i]-times[i-1] if i else None)
        expected = np.exp(d.log_weights[:3]).sum()
        self.assertAlmostEqual(breaks(z, times=times)[-1], expected)
        np.testing.assert_equal(breaks(z[:4], times=times[:4]), breaks(z, times=times)[:4])

    def test_heading_interpolation(self):
        t = np.array([0, 30, 90, 180, 240, 420])
        heading = np.array([350, 358, 2, 511, 90, 100])
        np.testing.assert_allclose(heading_change(t, heading), [10, 4, np.nan, np.nan, np.nan, np.nan])

    def test_calibration_is_separate_by_speed(self):
        history = np.array([[0, 1, 2], [1, 3, 4]])
        factors = scales([history])
        np.testing.assert_equal(factors, [1, 3])
        result = interval_scores(np.array([[0, 2, 3], [1, 1, 3]]), factors)
        np.testing.assert_allclose(result, [[0, 3, 2.85], [1, 9, .3]])

    def test_batch_selection_and_experimental_release(self):
        allow = np.array([True, True, False, True])
        np.testing.assert_equal(eligible(np.array([0,1,2,4,5]), allow), [0,1,0,0,1])
        self.assertTrue(experimental_release(True, 4, True))
        self.assertFalse(experimental_release(False, 4, True))
        self.assertFalse(experimental_release(True, 3, True))
        self.assertFalse(experimental_release(True, 4, False))

    def test_reliability_and_fallback(self):
        np.testing.assert_equal(support([0,1,2,4,5]), [0,1,2,2,3])
        day = np.repeat([[1, 3, 2], [2, 2, 4], [6, 10, 1]], [2, 20, 20], axis=0)
        allow = reliable([day]*3)
        np.testing.assert_equal(allow, [False, False, False, True])
        v = np.array([2., 0.])
        history = (np.arange(2), np.zeros((2, 2)), np.tile(v, (2, 1)), np.zeros((2, 5, 2)))
        with patch('policy.plan') as rollout:
            paths, prob = predict(history, np.zeros(2), v, None, allow)
            rollout.assert_not_called()
        np.testing.assert_equal(paths[0], MINUTES[:, None]*v)
        np.testing.assert_equal(prob, [1])
