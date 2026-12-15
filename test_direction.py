import unittest

import numpy as np

from direction import clean_legs, direction, replay
from engine import Settings
from forecast_data import from_tracks


class DirectionTest(unittest.TestCase):
    def test_wrap_and_missing_heading(self):
        north = np.array([0., 2.])
        east = np.array([2., 0.])
        np.testing.assert_allclose(direction(north, north, north, 511), north)
        np.testing.assert_allclose(direction(east, -east), east)
        self.assertLess(direction(north, north, north, 359)[0], 0)
        self.assertAlmostEqual(np.linalg.norm(direction(east, north, north, 90)), 2.)

    def test_reject_both_legs_at_bad_status(self):
        t = np.arange(5)*60
        xy = np.column_stack((t, 0*t))
        np.testing.assert_array_equal(clean_legs(t, xy, np.array([0, 0, 1, 0, 0])),
                                      [False, True, False, False, True])

    def test_future_fix_cannot_change_forecast(self):
        t = np.arange(14)*60
        xy = np.column_stack((2*t, 0*t)).astype(float)
        data = from_tracks([(None, t, xy)])[:2]
        settings = Settings.fit([data]*5, [data]*3)
        extra = np.zeros((len(t), 3))
        extra[:, 1] = 90
        fixes, ends, alerts, _ = replay(settings, extra, t, xy)
        np.testing.assert_allclose(ends, np.zeros((4, 5)), atol=1e-10)
        self.assertEqual(len(fixes), 8)
        extra[6:, 1] = 180
        extra[6, 2] = 1
        xy[6, 1] = 30
        changed, later, flags, _ = replay(settings, extra, t, xy)
        np.testing.assert_allclose(np.array(changed)[0, :, 0], 30)
        np.testing.assert_allclose(np.array(changed)[0, :, 2], np.array(fixes)[0, :, 2])
        np.testing.assert_allclose(later[0], ends[0])
        np.testing.assert_equal(flags[0], alerts[0])

    def test_change_near_north_and_missing_heading(self):
        t = np.arange(12)*60
        xy = np.column_stack((0*t, 2*t))
        day = from_tracks([(None, t, xy)])[:2]
        settings = Settings.fit([day]*5, [day]*3)
        extra = np.zeros((len(t), 3))
        extra[5:, 1] = [359, 1, 8, 8, 511, 10, 10]
        _, ends, _, delays = replay(settings, extra, t, xy)
        self.assertEqual(len(delays), 1)
        self.assertTrue(np.isinf(delays[0]).all())
        np.testing.assert_allclose(np.array(ends)[:, 4], [1, 1])
