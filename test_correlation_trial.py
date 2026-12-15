import unittest
from unittest.mock import patch

import numpy as np

from correlation_trial import WINDOWS, batches, fit, scores, training_scale
from development import errors, onsets, scores as all_scores


class CorrelationTrialTest(unittest.TestCase):
    def test_common_component_and_batch_tail(self):
        for rho in (0., .2, .5, .8):
            chunks = list(batches('county', 101, 1503, rho))
            z = np.concatenate(chunks, axis=-1)
            self.assertEqual(z.shape, (7, 42, 1503))
            corr = np.corrcoef(z.reshape(7, -1))
            np.testing.assert_allclose(corr, rho + (1-rho)*np.eye(7), atol=.02)
            self.assertLess(abs(np.corrcoef(z[0, 0], z[0, 1])[0, 1]), .08)

    def test_scale_and_splits(self):
        for domain in ('county', 'vessel'):
            base = training_scale(domain, 0)
            self.assertAlmostEqual(training_scale(domain, .8)/base, np.sqrt(.2), places=12)
            a, b = [next(batches(domain, split, 10, .5)) for split in (1, 100)]
            self.assertFalse(np.array_equal(a, b))

    def test_matches_six_method_implementation(self):
        for domain in ('county', 'vessel'):
            noise = next(batches(domain, 101, 5, .5))
            for case in ('quiet', 'isolated', 'coordinated', 'fault'):
                z = errors(domain, noise, case)
                np.testing.assert_allclose(scores(z, .8), all_scores(z, .8)[[2, 4, 5]])

    def test_thresholds_use_matched_noise(self):
        domain, rho, split = 'county', .8, 3
        scale = training_scale(domain, rho)
        with patch.dict(WINDOWS, {domain: 20000}):
            cuts = fit(domain, split, scale, rho)
            counts = np.zeros(3, dtype=int)
            for noise in batches(domain, split, WINDOWS[domain], rho):
                x = scores(errors(domain, noise, 'quiet'), scale)
                counts += [onsets(v, t).sum() for v, t in zip(x, cuts)]
        np.testing.assert_array_equal(counts, [4000]*3)
