import unittest

import numpy as np

from motion_trial import scene
from signal_loss import boundary, gain, power
from tracking import innovations


class SignalLossTest(unittest.TestCase):
    def test_direct_covariance_and_shift(self):
        for n in (2, 4, 6, 8, 16):
            p = np.arange(n+1)/n
            for rho in (-1/n, 0, .25, .5, .75, .9):
                covariance = (1-rho)*np.eye(n+1) + rho
                for weight in (0, .4, 1):
                    contrast = np.r_[1., np.full(n, -weight/n)]
                    sd = np.sqrt(contrast @ covariance @ contrast)
                    shifts = np.tri(n+1)
                    expected = shifts @ contrast / sd
                    np.testing.assert_allclose(gain(n, p, rho, weight), expected, atol=1e-12)

    def test_equal_power_and_both_sides(self):
        for n in (2, 4, 6, 8, 16):
            for p in np.arange(n)/n:
                rho = boundary(n, p)
                for shift in (.5, 1, 1.5, 2, 3):
                    self.assertAlmostEqual(power(shift*gain(n, p, rho)), power(shift))
                    self.assertLess(power(shift*gain(n, p, rho-.001)), power(shift))
                    self.assertGreater(power(shift*gain(n, p, rho+.001)), power(shift))

    def test_shared_event_and_invalid_limits(self):
        self.assertEqual(boundary(4, 1), 1)
        self.assertAlmostEqual(power(3*gain(4, 1, .999)), .05)
        self.assertAlmostEqual(power(-2), .5160052739761748)
        for args in [(0, 0, 0), (4, 1.1, 0), (4, .5, 1), (4, .5, -.26)]:
            with self.assertRaises(ValueError):
                gain(*args)

    def test_partial_weight_can_outperform_both_endpoints(self):
        weights = np.linspace(0, 1, 101)
        powers = [power(2*gain(4, .25, .5, b)) for b in weights]
        self.assertEqual(weights[np.argmax(powers)], .5)
        self.assertGreater(powers[50], powers[0])
        self.assertLess(powers[-1], powers[0])

    def test_partial_turn_scales_the_whole_innovation_sequence(self):
        noise = np.random.default_rng(82).normal(0, 5, (5, 40, 2))
        t, quiet = scene(noise, 'steady')
        _, turn = scene(noise, 'group_turn')

        def residuals(points):
            return np.array([innovations(t, track, 5, .002)[2][:, 1] for track in points])

        base = residuals(quiet)
        for count in range(5):
            points = quiet.copy()
            points[:count+1] = turn[:count+1]
            change = residuals(points) - base
            np.testing.assert_allclose(change[0] - change[1:].mean(axis=0),
                                       (1-count/4)*change[0], atol=1e-12)
