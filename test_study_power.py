import unittest

import numpy as np

from study_power import CRITICAL, NORMAL, TARGET, paired_power, quiet_power, required


class StudyPowerTest(unittest.TestCase):
    def test_minimum_size(self):
        n = required(.5, .02, .02, .0025)
        for size in (n - 1, n):
            se = np.sqrt((.5 - .02**2) / size + .0025**2)
            self.assertEqual(NORMAL.cdf(.02 / se - CRITICAL) >= TARGET, size == n)

    def test_calibration_floor(self):
        self.assertIsNone(required(.5, 0, .02, .005))

    def test_impossible_pair(self):
        with self.assertRaises(ValueError):
            required(.01, .02, .02, 0)

    def test_paired_simulation(self):
        n = required(1, 0, .02, .0025)
        power = paired_power(np.random.default_rng(1), n, 1, 0, .02, .0025)
        self.assertAlmostEqual(power, TARGET, delta=.003)

    def test_quiet_counts(self):
        rng = np.random.default_rng(2)
        self.assertEqual(quiet_power(rng, 0, 1), 0)
        self.assertLess(quiet_power(rng, 100, 1), .55)
        self.assertGreater(quiet_power(rng, 4000, 2), TARGET)
