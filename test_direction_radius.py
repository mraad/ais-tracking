import unittest

import numpy as np

from direction_radius import calibrate, group, samples
from engine import Settings
from forecast_data import from_tracks


class DirectionRadiusTest(unittest.TestCase):
    def test_short_arc_and_invalid_heading(self):
        self.assertEqual(group([0, 2], 359), 0)
        self.assertEqual(group([0, 2], 5), 1)
        self.assertEqual(group([2, 0], 90), 0)
        for angle in (-1, 360, 511, np.nan):
            self.assertEqual(group([2, 0], angle), 2)

    def test_sparse_group_uses_valid_then_pooled(self):
        keys = np.repeat([0, 1, 2], [100, 99, 99])
        rows = np.column_stack((keys, (keys[:, None]+1)*np.arange(1, 6)))
        pooled, available, grouped = calibrate(rows)
        np.testing.assert_array_equal(grouped[0], np.arange(1, 6))
        np.testing.assert_array_equal(grouped[1], available[0])
        np.testing.assert_array_equal(grouped[2], pooled[0])
        self.assertEqual(grouped[1, -1], 10)
        self.assertEqual(grouped[2, -1], 15)

    def test_only_start_heading_selects_radius(self):
        t = np.arange(10)*60
        xy = np.column_stack((2*t, 0*t))
        data = from_tracks([(None, t, xy)])
        settings = Settings.fit([data[:2]]*5, [data[:2]]*3)
        a = np.column_stack((data, np.full(len(data), 90)))
        first = next(samples(settings, a))
        a[2:, 10] = 511
        np.testing.assert_array_equal(next(samples(settings, a)), first)
        a[1, 10] = 180
        other = next(samples(settings, a))
        self.assertEqual((first[0], other[0]), (0, 1))
        np.testing.assert_array_equal(first[1:], other[1:])

    def test_terminal_heading_changes_only_radius(self):
        from direction_radius import terminal

        t = np.arange(6)*60
        day = from_tracks([(None, t, np.column_stack((2*t, 0*t)))])
        settings = Settings.fit([day]*5, [day]*3)
        a = np.column_stack((day, np.full(len(day), 90)))
        radii = np.arange(1, 16).reshape(3, 5)
        before = list(terminal(settings, a, radii))
        a[-1, 10] = 511
        after = list(terminal(settings, a, radii))
        self.assertEqual(len(before), 5)
        self.assertEqual([r[:5] for r in before], [r[:5] for r in after])
        self.assertEqual(before[-1][-2:], ('aligned', 5))
        self.assertEqual(after[-1][-2:], ('missing', 15))
