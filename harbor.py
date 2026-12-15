"""Replay commercial AIS reports in New York Harbor in January 2023."""

import csv
import json
import xml.etree.ElementTree as ET
from collections import defaultdict
from datetime import datetime
from io import TextIOWrapper
from pathlib import Path
from zipfile import ZipFile

import numpy as np

from model import Detector
from tracking import R95, innovations

NEW_YORK = (-74.30, 40.48, -73.90, 40.80)
ORIGIN = (-74.1, 40.64)
METERS_PER_DEGREE = (84380, 111195)


def project(lon, lat):
    # shortcut: local spherical approximation, reproject for larger regions.
    return (lon - ORIGIN[0]) * METERS_PER_DEGREE[0], (lat - ORIGIN[1]) * METERS_PER_DEGREE[1]


def unproject(point):
    return point / METERS_PER_DEGREE + ORIGIN


def segments(rows, speed_limit=20, day=1, audit=None):
    date = datetime(2023, 1, day).date()
    west, south, east, north = NEW_YORK
    groups = defaultdict(dict)
    for row in rows:
        if len(row) < 11 or not row[10].isdigit() or not 70 <= int(row[10]) < 90:
            continue
        try:
            lat, lon = float(row[2]), float(row[3])
            if not (south <= lat <= north and west <= lon <= east):
                continue
            stamp = datetime.fromisoformat(row[1])
        except ValueError:
            continue
        if len(row[0]) != 9 or not row[0].isdigit() or stamp.date() != date:
            continue
        t = stamp.hour * 3600 + stamp.minute * 60 + stamp.second
        kind = 'Cargo' if int(row[10]) < 80 else 'Tanker'
        groups[row[0]].setdefault(t, (*project(lon, lat), kind))

    for fixes in groups.values():
        times = np.array(sorted(fixes))
        points = np.array([fixes[i][:2] for i in times])
        for indices in track_indices(times, points, speed_limit, audit):
            yield fixes[times[indices[0]]][2], times[indices], points[indices]


def track_indices(times, points, speed_limit=20, audit=None):
    """Split one sorted, deduplicated track without losing aligned fields."""
    dt = np.diff(times)
    distance = np.linalg.norm(np.diff(points, axis=0), axis=1)
    jumps = distance > speed_limit * dt
    if audit is not None:
        audit['speed'] += int(jumps.sum())
        audit['gap_only'] += int(((dt > 300) & ~jumps).sum())
    cuts = (dt > 300) | jumps
    for indices in np.split(np.arange(len(times)), np.flatnonzero(cuts) + 1):
        t = times[indices]
        if len(t) < 30:
            continue
        xy = points[indices]
        if np.linalg.norm(xy - xy[0], axis=1).max() >= 1000:
            yield indices


def extract(speed_limit, day=1, audit=None):
    with ZipFile(f'output/AIS_2023_01_{day:02}.zip') as archive:
        with TextIOWrapper(archive.open(f'AIS_2023_01_{day:02}.csv'), newline='') as source:
            rows = csv.reader(source)
            header = next(rows, [])
            if len(header) < 11 or header[:4] != ['MMSI', 'BaseDateTime', 'LAT', 'LON'] or header[10] != 'VesselType':
                raise ValueError('Unexpected NOAA archive format')
            tracks = sorted(segments(rows, speed_limit, day, audit), key=lambda track: track[1][0])
    if not tracks:
        raise ValueError('No eligible harbor tracks')
    return tracks


def save_tracks(tracks):
    with open('output/tracks.csv', 'w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(['segment', 'utc_seconds', 'east_m', 'north_m'])
        for name, (t, xy) in tracks.items():
            writer.writerows((name, time, *point) for time, point in zip(t, xy))


def evaluate(t, xy):
    pred, sd, z = innovations(t, xy, sigma=5, q=0.002)
    dt = np.diff(t)
    linear = xy[1:-1] + np.diff(xy[:-1], axis=0) * (dt[1:] / dt[:-1])[:, None]
    error = np.linalg.norm(xy[2:] - pred, axis=1)
    baseline = np.linalg.norm(xy[2:] - linear, axis=1)
    radius = sd * R95
    scores = []
    for correlations in [(0,), (-.5, 0, .5)]:
        axes = []
        for axis in z.T:
            detector = Detector(correlations)
            axes.append([detector.update(value) for value in axis])
        scores.append(np.array(axes))
    independent, path = scores
    metrics = np.column_stack((dt[1:], baseline, error, error <= radius,
                               independent[:, :, 1].mean(0), path[:, :, 1].mean(0)))
    frames = np.column_stack((t[2:], xy[2:], pred, radius, path[:, :, 2].T))
    return frames, metrics


def land():
    with ZipFile('output/counties.zip') as archive:
        with archive.open('cb_2023_us_county_500k.kml') as source:
            root = ET.parse(source)
    for county in root.iterfind('.//{*}Placemark'):
        if county.findtext('.//{*}SimpleData[@name="STATEFP"]') not in ('34', '36'):
            continue
        for ring in county.iterfind('.//{*}outerBoundaryIs//{*}coordinates'):
            points = [project(*map(float, s.split(',')[:2])) for s in ring.text.split()]
            if any(abs(x) < 30000 and abs(y) < 26000 for x, y in points):
                yield 'M' + ' '.join(f'{x:.0f},{-y:.0f}' for x, y in points) + 'Z'


def summarize(results):
    dt, linear, kalman, covered, independent, path = np.vstack(results).T
    report = [f'{len(results)} segments, {len(dt)} forecasts, median interval {np.median(dt):g} s']
    for label, errors in [('Two fixes', linear), ('Kalman', kalman)]:
        report.append(f'{label}: median {np.median(errors):.2f} m, RMSE {np.mean(errors**2)**.5:.2f} m')
    report.append(f'95% coverage: {covered.mean():.2%}')
    report.append(f'Mean log density per axis: independent {independent.mean():.4f}, path {path.mean():.4f}')
    return report


def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--no-speed-check', action='store_true')
    args = parser.parse_args()
    segments_found = extract(np.inf if args.no_speed_check else 20)
    tracks = {f'{kind} {i:02}': (t, xy) for i, (kind, t, xy) in enumerate(segments_found, 1)}
    replay = {}
    results = []
    for name, (t, xy) in tracks.items():
        frames, metrics = evaluate(t, xy)
        results.append(metrics)
        replay[name] = dict(start=np.column_stack((t[:2], xy[:2])).round(5).tolist(),
                            frames=frames.round(5).tolist())
    report = summarize(results)
    print(*report, sep='\n')
    if args.no_speed_check:
        return
    Path('docs/harbor-results.txt').write_text('\n'.join(report) + '\n')
    save_tracks(tracks)
    template = Path('replay.html').read_text()
    Path('docs/harbor.html').write_text(template.replace('LAND_PATH', ''.join(land())).replace(
        'TRACK_DATA', json.dumps(replay, allow_nan=False, separators=(',', ':'))))


if __name__ == '__main__':
    main()
