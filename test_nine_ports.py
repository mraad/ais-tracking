import unittest

import numpy as np

from engine import Settings
from forecast_data import from_tracks
from nine_ports import FIX, WINDOW, alert_scores, groups, radii, replay


class NinePortsTest(unittest.TestCase):
    def test_all_pairs_and_missing_data(self):
        angles = np.array([[359, 1, 0, 0], [2, 358, 0, 3],
                           [90, np.nan, 90, 90], [0, 5, 0, 0]])
        np.testing.assert_array_equal(groups(angles), [[0,0,0], [0,0,1], [0,2,2], [0,1,1]])

    def test_radii_ignore_test_outcomes_and_use_sparse_fallback(self):
        past = np.zeros(199, dtype=WINDOW)
        past['errors'][:100] = 10
        past['errors'][100:] = 20
        past['cell'][100:] = 1
        test = past[[0, -1]].copy()
        radius, local = radii(past, test)
        np.testing.assert_array_equal(local, [True, False])
        np.testing.assert_array_equal(radius[:, 6, 4], [10, 20])
        test['errors'] = 1e6
        np.testing.assert_array_equal(radii(past, test)[0], radius)

    def test_later_positions_only_change_reference(self):
        t = np.arange(12)*60
        xy = np.column_stack((2*t, t*0))
        day = from_tracks([(None, t, xy)])[:2]
        settings = Settings.fit([day]*5, [day]*3)
        extra = np.tile([90, 90, 70], (len(t), 1))
        before = replay(settings, 6, (extra, t, xy), 0)[0][0]
        extra[4:, :2] = 270
        xy[4:, 1] = 15
        after = replay(settings, 6, (extra, t, xy), 0)[0][0]
        np.testing.assert_allclose(before[-3], after[-3])
        np.testing.assert_allclose(before[-1], 0, atol=1e-10)
        np.testing.assert_allclose(after[-1], 15, atol=1e-10)

    def test_alert_delay_uses_elapsed_seconds_and_respects_reset(self):
        a = np.zeros(9, dtype=FIX)
        a['day'] = [4, 5] + [6]*7
        a['run'] = [4, 5, 1, 2, 3, 4, 5, 6, 7]
        a['time'] = np.arange(9)*70
        a['heading'][5:] = 6
        a['prob'][[0,1,6]] = .8
        self.assertEqual(next(alert_scores(a))[-3:], (1, 1, 70))
        a['run'][7:] = [1, 2]
        self.assertEqual(next(alert_scores(a))[-3:], (0, 0, ''))
