import unittest

import numpy as np

from adaptive import neighbors
from february import factors, strata
from study_data import with_heading


class FebruaryTest(unittest.TestCase):
    def test_boundary_and_order(self):
        xy = np.array([[300,400],[400,301],[0,0],[-20,0],[1,0]])
        velocity = np.array([[1,0],[0,0],[1,1],[.5,0],[0,0]])
        np.testing.assert_equal(neighbors(xy, velocity, np.zeros(2), np.zeros(2)), [4,3,0])

    def test_metadata_is_from_previous_fix(self):
        t = np.array([1, 2, 64, 180])
        xy = np.column_stack((t, 0*t))
        extra = np.array([[90,20],[90,30],[100,60],[110,80]])
        a = with_heading([(extra,t,xy)], include_type=True)
        np.testing.assert_equal(a[:,10:], [[100,30,62],[110,60,116]])
        np.testing.assert_equal(strata(a)['Interval'], [[1,0],[1,1]])

    def test_no_current_error_leakage_or_segment_carryover(self):
        a = np.zeros((4,13))
        a[2:,1] = 1
        a[:,7] = [3,3,0,3]
        np.testing.assert_equal(strata(a)['Previous error'][:,1], [0,1,0,0])
        for key, value in strata(a).items():
            b = a.copy()
            b[1,7:11] = 100
            np.testing.assert_equal(strata(b)[key][1], value[1])

    def test_holdout_needs_only_forecast_columns(self):
        a = np.zeros((4, 13))
        a[:, 4] = [0, 1, 2, 3]
        a[1, 7] = 3
        subset = strata(a[:, :10], previous_only=True)
        self.assertEqual(list(subset), ['Motion', 'Previous error'])
        for name, values in subset.items():
            np.testing.assert_array_equal(values, strata(a)[name])

    def test_sparse_and_unknown_cells(self):
        fit = np.repeat([[0,0],[0,1]], [100,99], axis=0)
        target = np.array([[0,0],[0,1],[0,2]])
        result = factors(fit, np.ones(len(fit)), target, np.array([2,3,4]))
        np.testing.assert_equal(result, [1,3,4])
