import unittest

import numpy as np

from development import calibrate, errors, onsets, sample, scores
from model import DEFAULT_HAZARD, Detector
from motion_trial import scene
from tracking import breaks, innovations


class DevelopmentTest(unittest.TestCase):
    def test_batch_matches_online(self):
        noise = sample('county', np.random.default_rng(12), 3)
        z = errors('county', noise, 'coordinated')
        for i in range(3):
            x = z[:, :, i]
            peers = np.mean([breaks(peer) for peer in x[1:]], axis=0)
            detector = Detector()
            d = []
            p = DEFAULT_HAZARD
            for t, value in enumerate(x[0]):
                if t:
                    odds = p/(1-p)*np.exp(2*(peers[t-1]-(1-(1-p)**3)))
                    detector.hazard = odds/(1+odds)
                d.append(detector.update(value)[2])
            c = breaks(x[0])
            e = breaks((x[0]-x[1:].mean(axis=0))/1.1)
            expected = np.array([abs(x[0]), breaks(x[0], (0,)), c, d, e, np.maximum(c, e)])
            np.testing.assert_allclose(scores(z, 1.1)[:, i], expected[:, -7:], atol=1e-13)

    def test_vessel_forecast_matches_pilot(self):
        noise = sample('vessel', np.random.default_rng(3), 2)
        xy = np.zeros((*noise.shape[:2], 2))
        xy[:, :, 1] = noise[:, :, 0]*5
        t, tracks = scene(xy, 'turn')
        expected = [innovations(t, track, 5, .002)[2][:, 1] for track in tracks]
        np.testing.assert_allclose(errors('vessel', noise, 'isolated')[:, :, 0], expected)

    def test_peers_update_prior_one_step_later(self):
        z = sample('county', np.random.default_rng(7), 2)
        before = scores(z, 1)
        z[1:, -2] += 7
        after = scores(z, 1)
        np.testing.assert_array_equal(before[:, :, :-2], after[:, :, :-2])
        np.testing.assert_array_equal(before[3, :, -2], after[3, :, -2])
        self.assertFalse(np.allclose(before[3, :, -1], after[3, :, -1]))

    def test_common_shift_cancels(self):
        for domain in ('county', 'vessel'):
            noise = sample(domain, np.random.default_rng(18), 3)
            quiet = scores(errors(domain, noise, 'quiet'), 1)
            for case in ('coordinated', 'fault'):
                changed = scores(errors(domain, noise, case), 1)
                np.testing.assert_allclose(changed[4], quiet[4], atol=1e-13)
                np.testing.assert_allclose(changed[:, :, 0], quiet[:, :, 0])

    def test_threshold_sweep_matches_direct_counts(self):
        x = np.random.default_rng(5).integers(0, 100, (100, 7))
        candidates = np.unique(x[x >= np.quantile(x, .9)])
        for limit in (0, 1, 10, 50):
            best = max((count, t) for t in candidates
                       if (count := onsets(x, t).sum()) <= limit)
            self.assertEqual(calibrate(x, limit), best[1])
        np.testing.assert_array_equal(onsets(np.array([[2, 2, 1, 2, 2]]), 1),
                                      [[False, False, True, False]])
