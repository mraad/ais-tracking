import unittest

import numpy as np

from chart_trial import case_errors
from stagger import BEFORE, WINDOW, batches, outcomes, scheduled_errors, schedules
from target_trial import detectors


class StaggerTest(unittest.TestCase):
    def test_synchronous_endpoints_match_existing_cases(self):
        for domain in ('vessel', 'county'):
            noise = next(batches(domain, 45, 4, .5))
            all_peers = (0,)*(len(noise)-1)
            for case, offsets, target in [('quiet', (), False), ('isolated', (), True),
                                          ('peers_only', all_peers, False),
                                          ('coordinated', all_peers, True)]:
                z = scheduled_errors(domain, noise, offsets, target)
                np.testing.assert_allclose(z, case_errors(domain, noise, case), atol=1e-12)
                extended = np.array(detectors(z, 1, BEFORE+WINDOW+1))
                np.testing.assert_allclose(extended[:, :, BEFORE:], detectors(z, 1))

    def test_wave_timing_and_unchanged_streams(self):
        for domain in ('vessel', 'county'):
            noise = next(batches(domain, 92, 2, .2))
            quiet = scheduled_errors(domain, noise, (), False)
            for _, offsets in schedules(len(noise)-1):
                z = scheduled_errors(domain, noise, offsets, False)
                np.testing.assert_array_equal(z[0], quiet[0])
                np.testing.assert_array_equal(z[len(offsets)+1:], quiet[len(offsets)+1:])
                for j, offset in enumerate(offsets, start=1):
                    onset = offset-WINDOW
                    np.testing.assert_array_equal(z[j, :onset], quiet[j, :onset])
                    self.assertTrue(np.all(z[j, onset] > quiet[j, onset]))

    def test_active_alert_and_elapsed_delay(self):
        x = np.zeros((3, 3, BEFORE+WINDOW+1))
        x[:, 0, BEFORE:] = 2
        x[:, 1, BEFORE+1] = 2
        x[:, 2, -1] = 2
        pre, hit, delay = outcomes(x, [[1, 1, 1]])
        np.testing.assert_array_equal(pre[0], [1, 0, 0])
        np.testing.assert_array_equal(hit[0], [0, 1, 1])
        np.testing.assert_array_equal(delay[0], [6, 0, 5])

    def test_invalid_schedule(self):
        noise = next(batches('county', 0, 1, 0))
        for offsets in [(-4,), (6,), (0,)*7]:
            with self.assertRaises(ValueError):
                scheduled_errors('county', noise, offsets, True)
