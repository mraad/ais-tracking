import unittest

import numpy as np

from chart_trial import case_errors
from delivery import (CASES, FITS, START, align, batches, counts, decisions,
                      detectors, innovations, schedule)


class DeliveryTest(unittest.TestCase):
    def setUp(self):
        self.noise = next(batches('vessel', 31, 8, .5))

    def test_synchronous_matches_original(self):
        a = schedule('sync')
        for case in CASES:
            original = case_errors('vessel', self.noise, case)
            z = innovations(self.noise, case, a)
            np.testing.assert_allclose(z[:, 2:], original, atol=1e-12)
            np.testing.assert_allclose(decisions(z, align(a), 0, .9), detectors(original, .9))

    def test_receipt_time_and_target_clock(self):
        a = schedule('target_delay')
        target, peers, _ = align(a)
        np.testing.assert_array_equal(a[0, target[-5:]], [15, 25, 35, 45, 55])
        self.assertTrue(np.all(peers <= target))
        self.assertTrue(np.all(a[0, target] < 60))
        a = schedule('mixed_delay')
        target, peers, age = align(a)
        self.assertTrue(np.all(a[np.arange(1, 5)[:, None], peers] <= a[0, target]))
        np.testing.assert_array_equal(age[-6:], [10, 20, 20, 20, 20, 20])

    def test_late_fix_cannot_change_earlier_decisions(self):
        a = schedule('peer_delay')
        def run(noise):
            return decisions(innovations(noise, 'isolated', a), align(a), 10, 1)
        changed = self.noise.copy()
        changed[1:, START+2:] += 3
        np.testing.assert_array_equal(run(self.noise)[:, :, :4], run(changed)[:, :, :4])

    def test_missing_fixes_never_assimilated(self):
        for name in ('target_gap', 'peer_gap', 'alternating'):
            a = schedule(name)
            changed = self.noise.copy()
            changed[np.isinf(a)] += 100
            x = innovations(self.noise, 'coordinated', a)
            y = innovations(changed, 'coordinated', a)
            np.testing.assert_array_equal(x, y)
            values = decisions(x, align(a), 0, 1)
            self.assertTrue(np.isfinite(values).all())
            if name == 'peer_gap':
                np.testing.assert_array_equal(values[0, :, 1:4], values[2, :, 1:4])

    def test_blackout_is_a_miss_and_fallback_uses_c_cut(self):
        a = schedule('blackout')
        x = decisions(innovations(self.noise, 'isolated', a), align(a), 0, 1)
        cuts = np.tile([.4, .8, .7], (FITS, 1))
        hits, delay, _ = counts(x, cuts, np.array([False]), np.array([], int))
        self.assertFalse(hits.any())
        self.assertTrue(np.all(delay == 60*FITS))
        values = np.tile([.1, .5, .6], (3, 1, 1))
        hits, delay, totals = counts(values, cuts, np.array([False, True, True]), [30, 40])
        self.assertTrue(np.all(totals == 1))
        self.assertTrue(np.all(delay == 30*FITS))
