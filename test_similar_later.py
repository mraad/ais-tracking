import unittest
from unittest.mock import patch

import numpy as np

import similar_later


class LaterTest(unittest.TestCase):
    def test_ships_follow_the_segments_of_the_daily_table(self):
        segments = [(np.full((3, 1), ship), None, None) for ship in (111., 222., 333.)]
        table = np.zeros((4, 10))
        table[:, 1] = 0, 0, 2, 2  # segment 1 was too short for the table
        with (patch.object(similar_later, 'archive_tracks', return_value={'Houston': segments, 'New York': segments}),
              patch.object(similar_later, 'load_february', return_value=table)):
            found = similar_later.ships(20)
        self.assertEqual(list(found), ['Houston'])
        np.testing.assert_array_equal(found['Houston'], [111, 333])

    def test_report_separates_ships_of_the_history(self):
        keys = np.array([[20, 0], [20, 1], [21, 0]])
        errors = np.arange(3.)[:, None, None] * np.ones((3, 5, 5))
        later = {day: np.array([111., 222.]) for day in similar_later.DAYS}
        with (patch.object(similar_later, 'evaluate', return_value=(keys, errors, None, np.array([True, True, False]))),
              patch.object(similar_later, 'groups', side_effect=lambda k, m, known: [('new', ~known), ('old', known)])):
            rows = list(similar_later.report('Houston', {111.}, later))
        self.assertEqual([(r[1], r[2], r[4], r[7]) for r in rows[::5]], [('new', 1, 1, '1.0'), ('old', 2, 1, '1.0')])

    def test_without_top_drops_the_ships_that_gain_most(self):
        ship, change = np.array([0, 0, 1, 2]), np.array([-50., -50, 4, -2])
        self.assertEqual(similar_later.without_top(ship, change, 1), 1)
        self.assertTrue(np.isnan(similar_later.without_top(ship, change)))


if __name__ == '__main__':
    unittest.main()
