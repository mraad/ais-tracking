import unittest
from datetime import datetime, timedelta

from io import BytesIO
from unittest.mock import patch
from zipfile import ZipFile

import numpy as np

from harbor import evaluate, extract, segments
from study_data import archive_tracks


class HarborTest(unittest.TestCase):
    def test_missing_archive_columns(self):
        for header in ('', 'MMSI,BaseDateTime,LAT,LON', 'MMSI,BaseDateTime,LAT,LON,,,Heading'):
            data = BytesIO()
            with ZipFile(data, 'w') as archive:
                archive.writestr('AIS_2023_01_01.csv', header)
            for module, reader, arg in [('harbor', extract, 20), ('study_data', archive_tracks, 1)]:
                with self.subTest(header=header, module=module), patch(
                    module + '.ZipFile', return_value=ZipFile(data)
                ), self.assertRaisesRegex(ValueError, 'Unexpected'):
                    reader(arg)

    def test_clean_and_split(self):
        def row(t, lon):
            stamp = datetime(2023, 1, 1) + timedelta(seconds=t)
            return ['123456789', stamp.isoformat(), '40.6', str(lon)] + [''] * 6 + ['70']

        rows = [row(t + 60 * i, lon + .001 * i)
                for t, lon in [(0, -74.2), (1800, -74.1), (4200, -74.07)]
                for i in range(30)]
        rows.reverse()
        rows.extend([row(60, -74), row(2000, 'nan'), row(3900, -74.05)[:-1] + ['30']])
        audit = {'speed': 0, 'gap_only': 0}
        tracks = list(segments(rows, audit=audit))
        self.assertEqual(audit, {'speed': 1, 'gap_only': 1})
        self.assertEqual([(kind, t[0], len(t)) for kind, t, _ in tracks],
                         [('Cargo', 0, 30), ('Cargo', 1800, 30), ('Cargo', 4200, 30)])

    def test_forecast_precedes_fix(self):
        t = np.array([0, 40, 110, 200])
        xy = np.column_stack((t, -t))
        frames, metrics = evaluate(t, xy)
        np.testing.assert_allclose(metrics[:, 1:3], 0)
        xy[-1, 0] += 500
        changed, scores = evaluate(t, xy)
        np.testing.assert_equal(frames[:, 3:6], changed[:, 3:6])
        self.assertEqual(scores[-1, 3], 0)
        self.assertEqual(scores[-1, 2], 500)
