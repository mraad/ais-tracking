import unittest
from unittest.mock import patch

import numpy as np

from delivery import FITS, START, align, schedule
from recovery import GAPS, WAITS, evaluate, recovery_mask


class RecoveryTest(unittest.TestCase):
    def test_wait_starts_on_first_complete_return(self):
        for gap in GAPS:
            for wait in WAITS:
                mask = recovery_mask(align(schedule(gap)), wait)
                missing = 3 if gap == 'peer_gap' else 0
                self.assertEqual(mask.tolist(), [False]+[True]*(missing+wait)+[False]*(3-wait))

    def test_new_loss_restarts_wait(self):
        arrivals = schedule('sync')
        arrivals[1, [START, START+2]] = np.inf
        self.assertEqual(recovery_mask(align(arrivals), 2).tolist(),
                         [False, True, True, True, True, True, False])

    @patch('recovery.QUIET', 600)
    @patch('recovery.vessel_fits', return_value=(1, np.ones((FITS, 3))*.5))
    @patch('recovery.decisions')
    def test_all_fits_and_control_must_pass(self, score, fits):
        for fail_control in (False, True):
            def fake(z, *args):
                values = np.zeros((3, z.shape[-1], 7))
                if z.shape[-1] == 500:
                    values[:, 0, 4] = .6
                    values[1, 1, 4] = .6
                    if fail_control:
                        values[0, 2, 4] = .6
                return values
            score.side_effect = fake
            rows, passed = evaluate(.8, 'peer_gap', 'quiet')
            self.assertEqual(rows[0][10], 1+fail_control)
            if fail_control:
                self.assertFalse(passed)
            else:
                self.assertNotIn((1, 0), passed)
                self.assertIn((1, 1), passed)
                self.assertIn((2, 0), passed)
