import unittest
from unittest.mock import patch

import numpy as np

from paths import (MINUTES, branches, calibration, integrate, paired_plans,
                   path_controls, plan, score, smooth_noise, windows)


class PathTest(unittest.TestCase):
    def test_windows_use_only_past_velocity_and_stop_at_gaps(self):
        a = np.zeros((8, 10))
        a[:, 0] = np.arange(8) * 60
        a[:, 2] = a[:, 0] * 3
        _, pos, v, truth = next(windows(a))
        np.testing.assert_equal(truth[:, 0], MINUTES * 3)
        a[2:, 3] = 100
        changed = next(windows(a))
        np.testing.assert_equal(changed[1], pos)
        np.testing.assert_equal(changed[2], v)
        self.assertFalse(np.array_equal(truth, changed[3]))
        a[4:, 0] += 90
        self.assertFalse(list(windows(a)))
        a[4:, 0] -= 90
        a[4:, 1] = 1
        self.assertFalse(list(windows(a)))

    def test_one_vote_per_segment(self):
        v = np.array([3., 0.])
        tracks = np.zeros((4, 5, 2))
        tracks[:, -1, 1] = [-200, -240, 0, 200]
        history = np.array([0, 0, 1, 2]), np.zeros((4, 2)), np.tile(v, (4, 1)), tracks
        routes, probability = branches(history, np.zeros(2), v)
        np.testing.assert_allclose(probability, [1/3]*3)
        self.assertIsNone(branches(history, np.zeros(2), -v))
        predicted, ess = plan(v, routes, smooth_noise(5, 42) * [.14, .25])
        self.assertEqual(predicted.shape, tracks[1:].shape)
        self.assertTrue(np.all(ess >= 1))

    def test_seeded_controls_and_shared_candidates(self):
        for seed in (42, 43, 44):
            np.testing.assert_array_equal(path_controls(seed),
                                          smooth_noise(5, seed)*[np.deg2rad(8), .25])
        controls = path_controls()
        v = np.array([3., 0.])
        routes = integrate(v, controls[:2])

        def penalty(samples):
            return 5 * (samples[:, -1, 1] < 0)

        with patch('paths.integrate', wraps=integrate) as calls:
            free, channel = paired_plans(v, routes, controls, penalty)
        self.assertEqual(sum(call.args[1] is controls for call in calls.call_args_list), 1)
        np.testing.assert_array_equal(free, plan(v, routes, controls)[0])
        np.testing.assert_array_equal(channel, plan(v, routes, controls, penalty)[0])
        self.assertFalse(np.array_equal(free, channel))

    def test_turn_and_energy(self):
        controls = np.zeros((5, 2))
        controls[0, 0] = np.pi/2
        path = integrate([2, 0], controls)
        np.testing.assert_allclose(path[:, 1], MINUTES * 2)
        np.testing.assert_allclose(path[:, 0], 0, atol=1e-10)
        self.assertEqual(score(path[None], np.ones(1), path), (0, 0))
        routes = np.array([path, path + [6, 0]])
        np.testing.assert_allclose(score(routes, np.array([.5, .5]), path), [1.5, 3])

    def test_corrected_calibration(self):
        train = np.zeros((1, 10))
        train[0, 4] = 2
        train[0, 7] = 1
        fit = np.zeros((2, 10))
        fit[1, 4] = 2
        fit[:, 7] = [2, 4]
        np.testing.assert_equal(calibration(train, fit), [2, 3])
