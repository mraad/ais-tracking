"""Prepare local, identifier-free forecast arrays for the follow-up study."""

import argparse
import csv
from datetime import date
from io import TextIOWrapper
from pathlib import Path
from zipfile import ZipFile

import numpy as np

from forecast_data import from_tracks
from regions import BOXES, MIAMI, commercial, tracks


def load_february(name, day):
    with np.load(f'output/feb_{day}.npz') as data:
        return data[name]


def archive_tracks(day, month=1, *, identity=False):
    """Tracks per region. With ``identity``, the only extra column is the vessel identifier: keep it out of the tables."""
    stamp = date(2023, month, day)
    stem = f'AIS_{stamp:%Y_%m_%d}'
    boxes = dict(BOXES)
    if month == 2:
        boxes['Miami'] = MIAMI
    selected = {name: [] for name in boxes}
    with ZipFile(f'output/{stem}.zip') as file, TextIOWrapper(file.open(stem+'.csv'), newline='') as source:
        rows = csv.reader(source)
        header = next(rows, [])
        if len(header) < 11 or header[:4] != ['MMSI','BaseDateTime','LAT','LON'] or header[6] != 'Heading' or header[10] != 'VesselType':
            raise ValueError('Unexpected AIS columns')
        for r in rows:
            if len(r) < 11:
                continue
            try:
                lat, lon = float(r[2]), float(r[3])
            except ValueError:
                continue
            if month == 2 and MIAMI[0] <= lon <= MIAMI[2] and MIAMI[1] <= lat <= MIAMI[3]:
                selected['Miami'].append([*r[:4], r[6] or 'nan', r[10] if r[10].isdigit() else -1])
            if not r[10].isdigit() or not 70 <= int(r[10]) < 90:
                continue
            for name, (w, s, e, n) in BOXES.items():
                if w <= lon <= e and s <= lat <= n:
                    selected[name].append([*r[:4], r[6] or 'nan', r[10]])
    if identity:
        selected = {name: [[*r[:4], r[0]] for r in rows] for name, rows in selected.items()}
    return {name: list(tracks(rows, stamp, boxes[name])) for name, rows in selected.items()}


def archive(day, month=1):
    return {name: with_heading(segments, month == 2)
            for name, segments in archive_tracks(day, month).items()}


def with_heading(segments, include_type=False, *, heading_column=0):
    data = from_tracks(segments)
    if not segments:
        return np.empty((0, 13 if include_type else 11))
    if include_type:
        # Only the previous report's type is available when forecasting.
        features = np.vstack([np.column_stack((extra[2:, heading_column], extra[1:-1, 1], np.diff(t[1:])))
                              for extra, t, _ in segments])
        return np.column_stack((data, features))
    headings = np.concatenate([extra[2:, heading_column] for extra, _, _ in segments])
    return np.column_stack((data, headings))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('source', choices=['csv', 'miami', 'archive', 'february'])
    parser.add_argument('path_or_day')
    args = parser.parse_args()
    Path('output').mkdir(exist_ok=True)
    if args.source == 'february':
        day = int(args.path_or_day)
        np.savez(f'output/feb_{day}.npz', **archive(day, 2))
    elif args.source == 'archive':
        day = int(args.path_or_day)
        np.savez(f'output/study_2023_{day}.npz', **archive(day))
    elif args.source == 'csv':
        data = commercial(Path(args.path_or_day))
        for day in range(1, 8):
            np.savez(f'output/study_2020_{day}.npz', **{name: rows[day-1] for name, rows in data.items()})
    else:
        from miami import daily_tracks
        for day, segments in enumerate(daily_tracks(Path(args.path_or_day)), 1):
            np.save(f'output/study_miami_{day}.npy', with_heading(segments, heading_column=1))


if __name__ == '__main__':
    main()
