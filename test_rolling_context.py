import unittest

import numpy as np

from motion_trial import scene
from rolling import rolling_scores
from rolling_context import (LEVELS, MINUTES, RULES, SCALES, START, WINDOW,
                             onsets, report, series, vessel_errors)
from rolling_context_events import eligible, trial
from target_trial import detectors


class RollingContextTest(unittest.TestCase):
    def setUp(self):
        self.rng = np.random.default_rng(150)
        self.noise = self.rng.normal(0, 5, (2, START+WINDOW, 10))

    def test_matches_explicit_five_stream_replay(self):
        # Project actual correlated noise onto the target and conditional peer mean.
        independent = self.rng.normal(0, 5, (5, START+WINDOW, 10))
        common = self.rng.normal(0, 5, (1, START+WINDOW, 10))
        for j, (rho, scale) in enumerate(zip(LEVELS, SCALES)):
            y = np.sqrt(1-rho)*independent + np.sqrt(rho)*common
            other = (y[1:].mean(axis=0)-rho*y[0])/np.sqrt((1-rho)*(.25+rho))
            noise = np.stack((y[0], other))
            for case, name in [('isolated', 'turn'), ('coordinated', 'group_turn'),
                               ('peers_only', 'group_turn'), ('fault', 'shared_bias')]:
                _, xy = scene(np.zeros((5, START+WINDOW, 2)), name)
                if case == 'peers_only':
                    xy[0, :, 1] = 0
                raw = y+xy[:, :, 1, None]
                actual = trial(noise, case)[[0, 1+2*j, 2+2*j]]
                for t in range(WINDOW+1):
                    z = vessel_errors(raw[:, t:t+START])
                    expected = np.array(detectors(z, scale, width=1))[:, :, 0]
                    np.testing.assert_allclose(actual[:, :, t], expected, atol=1e-12)

    def test_c_matches_previous_study_and_future_does_not_leak(self):
        base = series(self.noise)
        np.testing.assert_allclose(base[0], rolling_scores(self.noise[:1]))
        changed = self.noise.copy()
        changed[:, -1] += 200
        np.testing.assert_array_equal(series(changed)[:, :, :-1], base[:, :, :-1])
        for case in ('isolated', 'coordinated', 'peers_only', 'fault'):
            np.testing.assert_allclose(trial(self.noise, case)[:, :, 0], base[:, :, 0])

    def test_new_minute_does_not_restart_alarm(self):
        x = series(self.rng.normal(0, 5, (2, START+2*WINDOW, 10)))
        cuts = x[:, :, WINDOW, None]*.95
        up = onsets(x, cuts)
        self.assertFalse(up[:, :, WINDOW].any())
        np.testing.assert_array_equal(up[:, :, WINDOW:], onsets(x[:, :, WINDOW:], cuts))

    def test_one_failed_minute_excludes_entire_rule(self):
        totals = np.full((len(RULES), len(MINUTES), 2), 4000)
        totals[1, 5] = 4401
        fields = 'rho age method threshold episodes onsets rate lo hi passed eligible'.split()
        def rows():
            return [dict(zip(fields, (str(v) if v is not None else '' for v in r)))
                    for r in report(totals, [.6]*len(RULES))]
        self.assertEqual(set(eligible(rows())), set(range(len(RULES)))-{1})
        with self.assertRaises(ValueError):
            eligible(rows()[:-1])
        totals[0, -1] = 3599
        self.assertFalse(eligible(rows()))
