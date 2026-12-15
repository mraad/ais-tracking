import unittest
from datetime import date

import numpy as np

from forecast_data import from_tracks
from miami import evidence, turn_proxy
from regions import BOXES, tracks


class RegionalTest(unittest.TestCase):
    def test_projection_date_and_duplicate_alignment(self):
        rows = [['123456789', f'2020-01-04T00:{i:02}:00', '33.70',
                 str(-118.30 + i*.001), str(i), '90'] for i in range(30)]
        rows.append([*rows[4][:4], '200', '100'])
        data = list(tracks(rows, date(2020, 1, 4), BOXES['Los Angeles']))
        self.assertEqual(len(data), 1)
        extra, times, xy = data[0]
        self.assertEqual(extra[4, 0], 4)
        self.assertAlmostEqual(xy[1, 0] - xy[0, 0], 92.47, delta=.2)
        self.assertEqual(times[-1], 1740)
        self.assertEqual(from_tracks(data).shape, (28, 10))
        self.assertFalse(list(tracks(rows, date(2020, 1, 4), BOXES['New York'])))
        with self.assertRaises(ValueError):
            list(tracks(rows, date(2023, 1, 4), BOXES['Los Angeles']))

    def test_turn_codes(self):
        rot = turn_proxy(np.array([0., 11., 245., 127., 128., 129., -1., 256.]))
        self.assertEqual(rot[0], 0)
        self.assertGreater(rot[1], 5)
        self.assertEqual(rot[1], -rot[2])
        self.assertTrue(np.isnan(rot[3:]).all())

    def test_heading_wrap_invalid_and_gap(self):
        t = np.array([0, 60, 120, 180, 240, 380])
        xy = np.column_stack((t * 2, t * 0))
        extra = np.column_stack(([0, 0, 11, 128, 245, 0], [357, 358, 4, 511, 8, 10]))
        result = evidence(extra, t, xy, np.zeros((4, 2)))
        self.assertEqual(len(result), 3)
        self.assertEqual(result[0, 2], 6)
        self.assertTrue(np.isnan(result[1, 1:3]).all())
        self.assertTrue(np.isnan(result[2, 2]))
