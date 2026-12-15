"""Use Miami broadcast fields as a separate check on position-only alerts."""

import argparse
import csv
import subprocess
from datetime import date
from itertools import groupby
from pathlib import Path

import numpy as np

from forecast_data import from_tracks
from regions import MIAMI, compare, tracks
from tracking import breaks


def turn_proxy(raw):
    """Interpret an unsigned storage byte as the signed AIS code, pending confirmation."""
    signed = np.where(raw >= 128, raw - 256, raw)
    usable = (raw >= 0) & (raw <= 255) & (np.abs(signed) <= 126)
    return np.where(usable, np.sign(signed) * (signed / 4.733)**2, np.nan)


def evidence(extra, t, xy, z):
    rot = turn_proxy(extra[2:, 0])
    prev, head = extra[1:-1, 1], extra[2:, 1]
    delta = (head - prev + 180) % 360 - 180
    heading = np.where((prev >= 0) & (prev < 360) & (head >= 0) & (head < 360), delta, np.nan)
    speed = np.linalg.norm(np.diff(xy[:-1], axis=0), axis=1) / np.diff(t[:-1])
    use = (speed >= 1) & (np.diff(t[1:]) <= 120) & (np.diff(t[:-1]) <= 120)
    high = np.maximum(breaks(z[:, 0]), breaks(z[:, 1])) >= .5
    onset = high & ~np.r_[False, high[:-1]]
    return np.column_stack((onset, rot, heading, np.diff(t[1:])))[use & (onset | ~high)]


def summary(rows):
    onset, rot, heading, interval = rows.T
    signed = np.isfinite(rot + heading) & (np.abs(rot) >= 5) & (np.abs(heading) >= 5)
    agree = np.sum(rot[signed]*heading[signed] > 0)
    lines = [f'Same direction for {agree}/{signed.sum()} large paired changes']
    for label, mask in [('Alert onset', onset == 1), ('Below threshold', onset == 0)]:
        lines.append(f'{label}: {mask.sum()} moving updates')
        for name, values in [('Turn proxy', rot), ('Heading change', heading)]:
            valid = values[mask & np.isfinite(values)]
            count = np.sum(np.abs(valid) >= 5)
            rate = f'{count/len(valid):.2%}' if len(valid) else 'unavailable'
            lines.append(f'{name}: {count}/{len(valid)} ({rate})')
    for label, use in [('Up to 60 s', interval <= 60), ('61–120 s', interval > 60)]:
        for name, mask in [('Onset', onset == 1), ('Below', onset == 0)]:
            valid = heading[use & mask & np.isfinite(heading)]
            if len(valid):
                large = np.sum(np.abs(valid) >= 5)
                lines.append(f'{label}, {name}: heading {large}/{len(valid)} ({large/len(valid):.2%})')
    return lines


def daily_tracks(geodatabase, *, diagnostics=False, status=False):
    sql = """SELECT MMSI, BaseDateTime, ST_Y(Shape), ST_X(Shape), ROT, Heading, ReceiverType, Status
             FROM Broadcast WHERE BaseDateTime >= '2009-01-01' AND BaseDateTime < '2009-02-01'
             ORDER BY BaseDateTime, OBJECTID"""
    cmd = ['ogr2ogr', '-f', 'CSV', '/vsistdout/', str(geodatabase.resolve(strict=True)),
           '-dialect', 'SQLite', '-sql', sql]
    tokens = {}

    def selected(rows):
        for row in rows:
            fields = row[:6]
            if diagnostics:
                token = tokens.setdefault(row[0], len(tokens))
                fields.extend([token, {'r': 1, 'b': 0}.get(row[6], -1)])
            if status:
                fields.append(row[7] or -1)
            yield fields

    count = 0
    with subprocess.Popen(cmd, stdout=subprocess.PIPE, text=True) as proc:
        source = csv.reader(proc.stdout)
        next(source, None)
        for stamp, rows in groupby(source, lambda row: row[1][:10].replace('/', '-')):
            day = date.fromisoformat(stamp)
            if day != date(2009, 1, count+1):
                raise ValueError('Expected consecutive January 2009 dates')
            count += 1
            yield list(tracks(selected(rows), day, MIAMI))
    if proc.returncode or count != 31:
        raise ValueError('Incomplete Miami export')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('geodatabase', type=Path)
    args = parser.parse_args()
    days, checks = [], []
    for segments in daily_tracks(args.geodatabase):
        data = from_tracks(segments)
        days.append(data)
        if len(days) > 5:
            start = 0
            for extra, t, xy in segments:
                end = start + len(t) - 2
                if np.any(np.linalg.norm(data[start:end, 4:6], axis=1) >= 1):
                    checks.append(evidence(extra, t, xy, data[start:end, 7:9]))
                start = end
    lines = compare('Miami all types, January 2009 days 6–7', days[:5], days[5:7])
    lines.extend(['January 6–31', *summary(np.vstack(checks))])
    print(*lines, sep='\n')
    Path('docs/miami.txt').write_text('\n'.join(lines)+'\n')


if __name__ == '__main__':
    main()
