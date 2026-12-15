import unittest
from unittest.mock import patch

import numpy as np

from chart_trial import chart, components, hit, losses, panel


class ChartTrialTest(unittest.TestCase):
    def test_loss_partition(self):
        # C crosses at 1. The maximum has no new onset at 2.
        c = np.array([[0, 1.5, 0, 0], [0, 1.5, 0, 0], [0, 3, 0, 0], [0, 3, 0, 1.5]])
        f = c.copy()
        f[:, 0] = [1.5, 0, 3, 3]
        for i in range(4):
            np.testing.assert_array_equal(losses(c[i:i+1], f[i:i+1], 1, 2), np.eye(4)[i])
        np.testing.assert_array_equal(losses(c, c, 1, 1), np.zeros(4))

    def test_common_shift_and_target_residual(self):
        z = np.zeros((5, 7, 2))
        z[:, -1, 0] = -5
        z[0, -1, 1] = 5
        np.testing.assert_allclose(components(z)[:, -1], [[-5, 1], [0, 4]])
        x = chart(z, np.array([1, 2]))
        np.testing.assert_array_equal(hit(x, 2), [True, False])

    def test_combined_alarm_counts_one_continuous_state(self):
        z = np.zeros((5, 7, 1))
        z[:, 0] = 4
        z[0, 1] = 5
        self.assertFalse(hit(chart(z, np.ones(2)), 3)[0])

    @patch('chart_trial.PANEL', 8)
    def test_peers_only_keeps_target_unchanged(self):
        for domain in ('county', 'vessel'):
            quiet = panel(domain, .5, 1, np.ones(2), 'quiet')
            peers = panel(domain, .5, 1, np.ones(2), 'peers_only')
            np.testing.assert_array_equal(quiet[0], peers[0])
            self.assertFalse(np.array_equal(quiet[2], peers[2]))
