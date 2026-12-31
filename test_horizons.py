import csv
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np

from engine import Settings, Tracker
from forecast_data import from_tracks
from horizons import centers, errors, export, update_routes


class HorizonTest(unittest.TestCase):
    def setUp(self):
        self.t = np.arange(9)*60
        self.xy = np.column_stack((self.t*2, self.t*0.))
        small = from_tracks([(None, self.t, self.xy)])[:2]
        self.settings = Settings.fit([small]*5, [small]*3)

    def test_constant_velocity_and_missing_future(self):
        scores = errors(self.settings, [(self.t,self.xy)])
        self.assertEqual(scores.shape, (3,2,5))
        np.testing.assert_array_equal(scores, np.zeros_like(scores))
        with self.assertRaises(ValueError):
            errors(self.settings, [(self.t[:5],self.xy[:5])])

    def test_terminal_forecast_needs_no_later_fix(self):
        with TemporaryDirectory() as folder:
            path = Path(folder)/'forecasts.csv'
            tracks = [(self.t[:2], self.xy[:2]), (self.t, self.xy*0)]
            self.assertEqual(export(self.settings, tracks, np.arange(1,6), path), 1)
            with path.open() as stream:
                rows = list(csv.DictReader(stream))
            self.assertEqual(len(rows), 5)
            from harbor import project
            last = rows[-1]
            np.testing.assert_allclose(project(float(last['longitude']), float(last['latitude'])),
                                       [720,0], atol=1e-7)
            self.assertEqual(float(rows[-1]['east_m']), 720)
            self.assertEqual(int(rows[-1]['lead_s']), 300)

    def test_skip_planning_across_future_gap(self):
        t = np.array([0, 60, 240, 360])
        xy = np.column_stack((2*t, 0*t))
        with patch.object(Tracker, 'paths') as plan:
            with self.assertRaisesRegex(ValueError, 'No complete moving windows'):
                errors(self.settings, [(t, xy)])
            plan.assert_not_called()

    def test_routes_use_only_days_before_the_test(self):
        day = from_tracks([(None, self.t, self.xy)])
        with patch('horizons.load_february', return_value=day) as load:
            updated = update_routes(self.settings, 'Houston')
        self.assertEqual([call.args for call in load.call_args_list], [('Houston', d) for d in range(1, 14)])
        self.assertGreater(len(updated.history[0]), len(self.settings.history[0]))
        np.testing.assert_array_equal(updated.scales, self.settings.scales)

    def test_ineligible_gap(self):
        track = Tracker(self.settings, 0, [0,0], 121, [242,0])
        self.assertIsNone(centers(track.paths()))
