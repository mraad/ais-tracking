import unittest
from unittest.mock import patch

import numpy as np

from attribution import components, counts, markers, peer_flags
from february import daily_scores


class AttributionTest(unittest.TestCase):
    def test_axes_follow_prior_course(self):
        velocity = np.array([[3, 0], [0, 4], [-2, 0]])
        errors = np.tile([2., -1.], (3, 1))
        rotated = components(velocity, errors)
        np.testing.assert_equal(rotated, [[2,-1], [-1,-2], [-2,1]])
        np.testing.assert_allclose(np.linalg.norm(rotated, axis=1), np.linalg.norm(errors, axis=1))

    def test_four_markers_and_invalid_data(self):
        extra = np.zeros((7, 4))
        extra[:, 1] = [90, 359, 1, 3, 8, 359, 511]
        extra[:, 3] = [0, 0, 0, 1, 1, 0, 0]
        np.testing.assert_equal(markers(extra), [0,1,2,3,-1])

    def test_nearest_other_vessel_at_same_second(self):
        rows = np.zeros((5, 8))
        rows[:, 0] = [60, 60, 60, 90, 60]
        rows[:, 1] = [1, 1, 2, 3, 4]
        rows[:, 2] = [0, 20, 1000, 0, 5000]
        rows[:, 7] = [1, 0, 1, 1, 1]
        np.testing.assert_equal(peer_flags(rows), [1, 1, 0, -1, -1])

    def test_count_exclusions(self):
        with patch('attribution.events', return_value=[
                [60, 1, 0, 0, -1, 1, 1, 1], [60, 2, 1, 1, 2, -1, 0, 1]]):
            result = counts([()])
        self.assertEqual(result.sum(), 1)
        self.assertEqual(result[0, 1, 1, 2], 1)

    def test_test_day_errors_cannot_set_their_own_radius(self):
        data = np.zeros((200, 13))
        data[:, 6:8] = 1
        future = data.copy()
        future[:, 7] = 10
        train = data[:2]
        scores = daily_scores(train, [data]*3 + [future, data], previous_only=True)
        np.testing.assert_equal(scores['Previous error'][0][:, 1], 1)
        np.testing.assert_equal(scores['Motion'][1][:, 1], 10)
