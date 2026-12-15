"""Replicate AIS forecasts with local January archives. Only aggregate results leave memory."""

import argparse
import csv
import subprocess
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import numpy as np

from forecast_data import day_data, from_tracks
from harbor import NEW_YORK, project, track_indices
from paths import calibration, corrected, five_minutes, library, moving, path_controls

# Bounds are west, south, east, north.
BOXES = {'New York': NEW_YORK,
         'Los Angeles': (-118.32, 33.65, -118.10, 33.82),
         'Houston': (-95.30, 29.25, -94.65, 29.79)}
MIAMI = (-80.30, 25.59, -79.75, 25.96)


def tracks(rows, date, box):
    west, south, east, north = box
    x0, y0 = (west + east)/2, (south + north)/2
    meters = 111195 * np.cos(np.deg2rad(y0))
    groups = defaultdict(dict)
    for key, stamp, lat, lon, *extra in rows:
        if len(key) != 9 or not key.isdigit():
            continue
        when = datetime.fromisoformat(stamp.replace('/', '-'))
        if when.date() != date:
            raise ValueError(f'Unexpected date in input for {date}')
        y, x = float(lat), float(lon)
        if not (west <= x <= east and south <= y <= north):
            continue
        xy = project(x, y) if box == BOXES['New York'] else ((x-x0)*meters, (y-y0)*111195)
        second = when.hour * 3600 + when.minute * 60 + when.second
        groups[key].setdefault(second, (*xy, *extra))

    for fixes in groups.values():
        times = np.array(sorted(fixes))
        points = np.array([fixes[t] for t in times], float)
        for idx in track_indices(times, points[:, :2]):
            yield points[idx, 2:], times[idx], points[idx, :2]


def commercial_days(folder, boxes, *, directions=False):
    filters = [f'(x between {w} and {e} and y between {s} and {n})' for w,s,e,n in boxes.values()]
    extra = """,
        coalesce(try_cast(Heading AS DOUBLE), 'nan'::DOUBLE),
        coalesce(try_cast(COG AS DOUBLE), 'nan'::DOUBLE),
        try_cast(VesselType AS INTEGER)""" if directions else ""
    for d in range(1, 8):
        date = datetime(2020, 1, d).date()
        path = (folder / f'AIS_{date:%Y_%m_%d}.csv').resolve(strict=True)
        sql = f"""SELECT MMSI, BaseDateTime, y, x{extra} FROM (
          SELECT *, try_cast(LAT AS DOUBLE) AS y, try_cast(LON AS DOUBLE) AS x
          FROM read_csv('{str(path).replace("'", "''")}', header=true, all_varchar=true)
          WHERE try_cast(VesselType AS INTEGER) BETWEEN 70 AND 89)
          WHERE {' OR '.join(filters)}"""
        data = subprocess.check_output(['duckdb', '-csv', '-noheader', '-c', sql], text=True)
        rows = list(csv.reader(data.splitlines()))
        yield {name: list(tracks(rows, date, box)) for name, box in boxes.items()}


def commercial(folder):
    days = {name: [] for name in BOXES}
    for day in commercial_days(folder, BOXES):
        for name, segments in day.items():
            days[name].append(from_tracks(segments))
    return days


def compare(name, fit, tests):
    train = np.vstack(fit[:2])
    scale = calibration(train, np.vstack(fit[2:5]))
    history = library(fit[:5])
    controls = path_controls()
    test = np.vstack(tests)
    base = np.linalg.norm(test[:, 7:9], axis=1) * test[:, 6]
    error = corrected(train, test) * test[:, 6]
    motion = moving(test)
    covered = error <= scale[motion.astype(int)] * test[:, 6]
    results = [five_minutes(history, a, controls) for a in tests if len(a)]
    scores = np.vstack([r[1] for r in results])
    lines = [name, f'{len(test)} reports, Kalman {base.mean():.2f} m, corrected {error.mean():.2f} m, '
             f'coverage {covered.mean():.2%}',
             f'Moving {motion.sum()}: {covered[motion].mean():.2%}, slow {(~motion).sum()}: '
             f'{covered[~motion].mean():.2%}, radius factors {scale[1]:.4f} moving, {scale[0]:.4f} slow',
             f'{len(scores)} of {sum(r[0] for r in results)} windows matched']
    if len(scores):
        lines.append(f'Energy in m: straight {scores[:,2].mean():.2f}, historical {scores[:,6].mean():.2f}, '
                     f'MPPI {scores[:,10].mean():.2f}')
    return lines


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('csv_folder', type=Path)
    args = parser.parse_args()
    days = commercial(args.csv_folder)
    lines = []
    for name, data in days.items():
        lines.extend(compare(name + ' 2020 days 6–7', data[:5], data[5:]))
    ny = days['New York']
    lines.extend(compare('New York 2020 to 2023 days 9–11', ny[:5], [day_data(d) for d in (9,10,11)]))
    lines.extend(compare('New York 2023 to 2020 days 1–7', [day_data(d) for d in range(1,6)], ny))
    print(*lines, sep='\n')
    Path('docs/regions.txt').write_text('\n'.join(lines)+'\n')


if __name__ == '__main__':
    main()
