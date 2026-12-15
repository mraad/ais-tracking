import unittest
from types import SimpleNamespace

import numpy as np

from departures import (ALERT, EXIT, ROUTE, historical_exits, probabilities,
                        paired_intervals, repeated_exit, turn)


class DepartureTest(unittest.TestCase):
    def test_crossings_use_original_positions_and_distinct_segments(self):
        grid = np.ones((4800,4800), bool)
        grid[:,2405:] = False
        origins = np.array([[0.,0], [0,0], [-200,0], [100,0]])
        velocity = np.tile([2.,0], (4,1))
        paths = np.zeros((4,5,2))
        paths[:,:,0] = [20,40,60,80,100]
        history = (np.array([1,1,2,3]), origins, velocity, paths)
        exits = historical_exits(SimpleNamespace(history=history, grid=grid))
        np.testing.assert_array_equal(exits[0], [1,1])
        self.assertFalse(repeated_exit(exits, origins[0], velocity[0]))
        exits[0][1] = 2
        self.assertTrue(repeated_exit(exits, origins[0], velocity[0]))
        self.assertFalse(repeated_exit(exits, origins[0], -velocity[0]))

    def test_unknown_bins_and_future_labels(self):
        train = np.zeros((3,8), int)
        train[:, EXIT] = [1,0,0]
        test = np.zeros((2,8), int)
        test[1, ROUTE] = 1
        p = probabilities(train, test, (ROUTE, ALERT))
        np.testing.assert_allclose(p, [.4, .4])
        test[:, EXIT] = 1
        np.testing.assert_array_equal(p, probabilities(train, test, (ROUTE, ALERT)))
        np.testing.assert_array_equal(p, probabilities(train, test, ()))

    def test_segment_intervals_are_reproducible(self):
        a = np.zeros((6,8), int)
        a[:,0] = [0,0,0,1,2,2]
        a[:,EXIT] = [1,0,0,1,1,0]
        rows = list(paired_intervals(a, [a]))
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows, list(paired_intervals(a, [a])))
        self.assertTrue(all(row.endswith('+0.000000 to +0.000000') for row in rows))

    def test_turn_requires_motion(self):
        velocity = np.array([2.,0])
        self.assertTrue(turn(velocity, np.array([[0,0],[0,100]])))
        self.assertFalse(turn(velocity, np.array([[0,0],[0,10]])))
        self.assertFalse(turn(velocity, np.array([[0,0],[100,0]])))
