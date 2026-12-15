import unittest

import numpy as np

from motion_trial import scene, scores
from paired_pilot import comparison, paired_counts


class PairedPilotTest(unittest.TestCase):
    def test_switches_survive_zero_net_change(self):
        ref = np.array([True, True, False, False])
        alt = np.array([True, False, True, False])
        self.assertEqual(paired_counts(ref, alt), (1, 1, 1, 1))
        series = np.stack([ref, alt], axis=1)[:, None, None, :]
        row, = comparison(['case'], ['base', 'other'], series, np.zeros(2), 0)
        self.assertEqual(row[4:9], (1, 1, 1, 1, 0))

    def test_common_displacements_cancel_only_in_relative_signal(self):
        noise = np.random.default_rng(17).normal(0, 5, (5, 40, 2))
        control = scores(*scene(noise, 'steady'))
        for case in ['shared_bias', 'group_turn']:
            changed = scores(*scene(noise, case))
            np.testing.assert_allclose(changed[:, 3], control[:, 3], atol=1e-12)
            self.assertFalse(np.allclose(changed[:, 2], control[:, 2]))
