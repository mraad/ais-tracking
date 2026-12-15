import csv
from pathlib import Path
import shutil
import subprocess
import unittest

import numpy as np

from study_data import with_heading


class MiamiTest(unittest.TestCase):
    def test_heading_after_rate_of_turn(self):
        t = np.arange(4) * 60
        xy = np.column_stack((t, 0*t))
        extra = np.array([[0, 20], [1, 21], [2, 22], [3, 511]])
        table = with_heading([(extra, t, xy)], heading_column=1)
        np.testing.assert_array_equal(table[:, 10], [22, 511])

    @unittest.skipUnless(shutil.which('duckdb'), 'DuckDB CLI required')
    def test_course_uses_only_adjacent_eligible_fixes(self):
        source = """seq,MMSI,BaseDateTime,x,y,h,Status
1,123456789,2009/01/01 00:00:00,-80,25.7,0,0
3,123456789,2009/01/01 00:01:00,-80.001,25.7,270,0
2,123456789,2009/01/01 00:01:00,-79.999,25.7,511,0
4,123456789,2009/01/01 00:02:00,-79.999,25.701,359,0
5,123456789,2009/01/01 00:03:00,-79.999,25.701,0,0
6,123456789,2009/01/01 00:04:00,-79.999,25.707,0,0
7,123456789,2009/01/01 00:05:00,-79.999,25.708,0,1
8,123456789,2009/01/01 00:06:00,-79.999,25.709,0,0
9,987654321,2009/01/01 00:07:00,-79.999,25.710,0,0
"""
        result = subprocess.check_output(
            ['duckdb', '-csv', '-nullvalue', '', '-c', Path('miami_course.sql').read_text()],
            input=source, text=True)
        rows = list(csv.DictReader(result.splitlines()))
        self.assertEqual([row['heading_deg'] for row in rows], ['', '359'])
        np.testing.assert_allclose([float(row['course_deg']) for row in rows], [90, 0])
