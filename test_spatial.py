import unittest

import numpy as np

from spatial import hotspots, interval, local_factors, scales
from trends import discoveries


class SpatialTest(unittest.TestCase):
    def test_prediction_does_not_use_target_error(self):
        a = np.zeros((90,10))
        a[:,2] = np.repeat([0,2000,4000], 30)
        ratio = np.repeat([.5,1.,2.], 30)
        target = a[::30].copy()
        original = local_factors(a, ratio, target)
        target[:,7:9] = 1e4
        np.testing.assert_array_equal(local_factors(a, ratio, target), original)
        np.testing.assert_allclose(original[:,1], [.5,1,2])
        self.assertLess(original[0,2], original[2,2])
        target[0,2] = 10000
        self.assertAlmostEqual(local_factors(a, ratio, target)[0,1], 1.)

    def test_repeated_cluster_without_trend(self):
        a = np.zeros((240,10))
        a[:,2] = np.repeat(np.arange(12),20)*2000
        ratios = np.zeros(len(a))
        ratios[:60] = 2
        history = [(a, ratios)] * 10
        tests, recurrent, passed = hotspots(history)
        self.assertIn((1,0), recurrent)
        self.assertFalse(passed)
        self.assertEqual(len(tests), 12)
        self.assertFalse(hotspots(history[:7])[0])
        self.assertEqual(discoveries({1:(1,.01),2:(1,.1)}), {1})

    def test_scales_and_segment_resampling(self):
        groups = np.repeat([[1,0],[1,1]], [100,100], axis=0)
        errors = np.repeat([2.,4.],100)
        np.testing.assert_equal(scales(groups,errors,groups), errors)
        rows = np.zeros((6,8))
        rows[:,0] = [0,0,0,1,1,2]
        rows[:,5:] = [3.,2.,5.]
        np.testing.assert_allclose(interval([rows]), [[-1,-1],[2,2],[3,3]])
