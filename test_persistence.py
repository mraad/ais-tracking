import unittest

import numpy as np

from delivery import FITS, align, decisions, innovations, schedule, vessel_fits
from persistence import (GAPS, MINUTES, RETURN, STEPS, followup, recovered,
                         scores, states, summarize)


class PersistenceTest(unittest.TestCase):
    def setUp(self):
        self.noise = np.random.default_rng(11).normal(size=(5, RETURN+STEPS, 12))

    def run_filter(self, name, noise):
        return innovations(noise, 'quiet', followup(name), deadline=30+60*MINUTES)

    def test_retained_scores_reproduce_first_minute(self):
        scale, cuts = vessel_fits(.5)
        for name in ('sync', *GAPS):
            a = schedule(name)
            short = innovations(self.noise[:, :a.shape[1]], 'quiet', a)
            old = decisions(short, align(a), 0, scale)[:, :, -4:].transpose(0, 2, 1)
            z = self.run_filter(name, self.noise)
            retained = scores(z, scale)
            np.testing.assert_allclose(retained[:, 1:4], old[:, 1:])
            expected = old[None] > cuts[:, :, None, None]
            if name == 'peer_gap':
                expected[:, :, 0] = expected[:, :1, 0]
            actual = dict(states(z, name, scale, cuts))['retain']
            np.testing.assert_array_equal(actual[:, :, :4], expected)

    def test_reset_clears_scores_and_keeps_motion(self):
        z = self.run_filter('peer_gap', self.noise)
        fresh = scores(z, 1, True)
        np.testing.assert_array_equal(fresh[:, 0], 0)
        np.testing.assert_array_equal(fresh[2, :2], fresh[0, :2])
        z[:, :RETURN] = 50
        np.testing.assert_array_equal(scores(z, 1, True), fresh)
        changed = self.noise.copy()
        changed[0, RETURN-1] += 2
        updated = self.run_filter('peer_gap', changed)
        self.assertFalse(np.allclose(z[0, RETURN], updated[0, RETURN]))

    def test_later_fixes_do_not_change_first_followup_minute(self):
        changed = self.noise.copy()
        changed[:, RETURN+6:] += 10
        for reset in (False, True):
            a, b = [scores(self.run_filter('target_gap', x), .8, reset)
                    for x in (self.noise, changed)]
            end = 6 if reset else 7
            np.testing.assert_array_equal(a[:, :end], b[:, :end])

    def test_onsets_span_minute_boundaries(self):
        active = np.zeros((FITS, 3, STEPS+1, 2), bool)
        active[:, :, 6:8] = True
        active[:, :, 9, 0] = True
        active[:, :, 11, 0] = True
        totals = summarize(active)
        np.testing.assert_array_equal(totals[0, 0, :2], [[2, 2], [2, 4]])
        self.assertFalse(totals[:, :, 2:].any())

    def test_recovery_requires_sustained_passes(self):
        self.assertEqual(recovered([True]*5), 0)
        self.assertEqual(recovered([True, True, False, True, True]), 3)
        self.assertIsNone(recovered([True, True, True, False, True]))
        self.assertIsNone(recovered([False]*5))
