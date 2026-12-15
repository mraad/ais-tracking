import unittest
from unittest.mock import patch

import numpy as np

from engine import Settings, Tracker, route_offset
from forecast_data import from_tracks
from replay_engine import replay


class EngineTest(unittest.TestCase):
    def setUp(self):
        self.t = np.arange(14)*60
        self.xy = np.column_stack((self.t*2, self.t*0.))
        self.data = from_tracks([(None, self.t, self.xy)])
        small = self.data[:2].copy()
        small[:, 7] = 1
        self.config = Settings.fit([small]*5, [small]*3)
        self.track = Tracker(self.config, 0, [0,0], 60, [120,0])

    def test_stream_matches_batch(self):
        self.xy[4:,1] = 60
        data = from_tracks([(None, self.t, self.xy)])
        for row, point in zip(data, self.xy[2:]):
            pred = self.track.forecast(row[0])
            np.testing.assert_allclose(pred.raw, row[2:4])
            self.assertEqual(pred.sd, row[6])
            ev = self.track.observe(row[0], point)
            np.testing.assert_array_equal(ev.forecast.center, pred.center)
            self.assertEqual(ev.forecast.radius, pred.radius)
            np.testing.assert_allclose(ev.z, row[7:9])
            self.assertAlmostEqual(ev.error, np.linalg.norm(point-pred.center))

    def test_replay_computes_one_prior_and_search_per_moving_fix(self):
        from tracking import Motion
        with patch.object(Motion, 'prior', autospec=True, side_effect=Motion.prior) as prior, \
                patch('engine.route_offset', wraps=route_offset) as search:
            fixes, _, _ = replay(self.config, [(None, self.t, self.xy)])
        self.assertEqual(prior.call_count, len(fixes))
        self.assertEqual(search.call_count, len(fixes))

    def test_rejection_preserves_state(self):
        for t, point in [(60,[0,0]), (361,[0,0]), (120,[np.nan,0]), (120,[2000,0])]:
            with self.assertRaises(ValueError):
                self.track.observe(t, point)
        np.testing.assert_equal(self.track.forecast(120).raw, [240,0])
        self.assertEqual(self.track.run, 0)

    def test_previous_only_and_gap(self):
        self.config.scales[1] = [2,6]
        p = self.track.forecast(120)
        self.assertEqual(p.radius, 2*p.sd)
        self.assertEqual(p.matches, 4)
        self.track.observe(120, [340,0])
        p = self.track.forecast(180)
        self.assertEqual(p.radius, 6*p.sd)
        ev = self.track.observe(250, [600,0])
        self.assertIsNone(ev.probabilities)
        self.assertIsNone(self.track.paths())
        self.assertEqual(self.track.run, 0)

    def test_fallback_and_replay(self):
        self.assertEqual(self.track.paths().method, 'straight')
        f, p, example = replay(self.config, [(None, self.t, self.xy)])
        self.assertEqual(f.shape, (12,9))
        self.assertEqual(p.shape, (6,12))
        np.testing.assert_allclose(p, 0)
        self.assertIsNone(example)

    def test_figures_without_releases_or_exits(self):
        import warnings
        from engine_figure import plt, render
        with warnings.catch_warnings(), patch('matplotlib.figure.Figure.savefig') as save, patch('builtins.print'):
            warnings.simplefilter('error', RuntimeWarning)
            render({'paths': np.zeros((2, 12))})
            save.assert_called_once_with('docs/engine-channel.png', dpi=165)
            self.assertEqual(sum(t.get_text() == 'No windows' for t in plt.gca().texts), 3)
            plt.close()

    def test_channel_and_warmup(self):
        from paths import library
        self.config.history = library([self.data])
        self.config.allow[:] = True
        self.assertIsNone(self.track.paths().channel)
        self.config.grid = np.ones((4800,4800), bool)
        for i in range(2, 6):
            ev = self.track.observe(self.t[i], self.xy[i]+[0, 100 if i == 5 else 0])
            if i < 5:
                self.assertFalse(ev.onset)
                self.assertFalse(self.track.paths().released)
        self.assertTrue(ev.onset)
        self.assertEqual(ev.direction, 'across')
        self.assertEqual(self.track.paths().method, 'straight')

    def test_release_with_history(self):
        from paths import library
        self.config.history = library([self.data])
        self.config.allow[:] = True
        self.config.grid = np.ones((4800,4800), bool)
        self.track.high = True
        self.track.run = 4
        paths = self.track.paths()
        self.assertTrue(paths.released)
        np.testing.assert_allclose(paths.channel, paths.free)
