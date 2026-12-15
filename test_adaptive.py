import unittest

import numpy as np

from adaptive import circles, exact_gain, guidance, rollout
from trends import local_scores, trend


class AdaptiveTest(unittest.TestCase):
    def test_rollout(self):
        goal = np.array([[0., 0.], [1., -.5]])
        result, ess = rollout(goal)
        np.testing.assert_allclose(result[0], 0, atol=1e-12)
        np.testing.assert_allclose(result[1], exact_gain()*goal[1], atol=.09)
        self.assertTrue(np.all((ess >= 1) & (ess <= 512.00001)))
        np.testing.assert_equal(result, rollout(goal)[0])
        with self.assertRaises(ValueError):
            rollout(goal, temperature=0)

    def test_no_target_error_in_forecasts(self):
        a = np.zeros((240, 10))
        a[:, 2] = (np.arange(len(a)) % 3) * 2000
        a[::2, 4] = 2
        a[:, 6] = 10
        a[:, 7:9] = np.random.default_rng(3).normal(size=(240, 2))
        target = a[:10].copy()
        original = circles(a, target)
        goal, matched = guidance(a, target)
        self.assertEqual(matched.sum(), 5)
        target[:, 7:] = 1e6
        for name, radius in circles(a, target).items():
            np.testing.assert_equal(radius, original[name])
            self.assertTrue(np.all(radius > 0))
        np.testing.assert_equal(goal, guidance(a, target)[0])

    def test_local_cluster_and_trend(self):
        data = np.zeros((60, 10))
        data[:, 2] = np.repeat(np.arange(12), 5) * 2000
        data[:15, 7] = 3
        self.assertGreater(local_scores(data)[1, 0], 2)
        self.assertFalse(local_scores(data[:10]))
        self.assertEqual(trend([2]*10), (0, 1))
        self.assertLess(trend(range(15))[1], .001)
        self.assertLess(trend(range(15, 0, -1))[0], 0)
