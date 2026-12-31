"""Repeat the comparison of similar.py on February 20-26 with every setting frozen.

Rule set before the run: similar tracks are better in a port only if the 95% interval of the
five-minute change against the route forecast is below zero. The columns by ship were added after the run.
"""
import csv
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from similar import LIBRARY, METHODS, evaluate, interval
from study_data import archive_tracks, load_february

PORTS = 'Houston', 'Miami'
DAYS = range(20, 27)


def ships(day):
    """Vessel identifier of each segment, in memory only. Order: the segments of the daily table."""
    found = {}
    for port, segments in archive_tracks(day, 2, identity=True).items():
        if port in PORTS:
            used = np.unique(load_february(port, day)[:, 1]).astype(int)
            found[port] = np.array([segments[k][0][0, 0] for k in used])
    return found


def groups(keys, matched, known):
    yield 'all', matched | True
    yield 'ship in the history', known
    yield 'ship not in the history', ~known
    yield 'close track', matched
    for day in DAYS:
        yield f'February {day}', keys[:, 0] == day


def without_top(ship, change, top=5):
    """Mean change without the ships that contribute most to a lower error."""
    total, count = np.bincount(ship, change), np.bincount(ship)
    rest = total.argsort()[top:]
    return total[rest].sum() / count[rest].sum() if len(rest) else np.nan


def report(port, history, later):
    keys, errors, _, matched = evaluate(port, DAYS)
    vessel = np.array([later[day][segment] for day, segment in keys])
    known = np.isin(vessel, list(history))
    for label, use in groups(keys, matched, known):
        segment = np.unique(keys[use], axis=0, return_inverse=True)[1].ravel()
        ship = np.unique(vessel[use], return_inverse=True)[1]
        for m, method in enumerate(METHODS):
            e = errors[use, m]
            change = e[:, -1] - errors[use, 2, -1]
            values = *interval(segment, change), *interval(ship, change), without_top(ship, change)
            yield [port, label, use.sum(), segment.max() + 1, ship.max() + 1, f'{100*matched[use].mean():.1f}', method,
                   *(f'{v:.1f}' for v in e.mean(axis=0)), f'{np.median(e[:, -1]):.1f}', *(f'{v:.1f}' for v in values)]


def rows_of(args):
    return list(report(*args))


def main():
    with ProcessPoolExecutor(9) as pool:
        days = [*LIBRARY, *DAYS]
        found = dict(zip(days, pool.map(ships, days)))
        jobs = [(port, set(np.concatenate([found[d][port] for d in LIBRARY])), {d: found[d][port] for d in DAYS})
                for port in PORTS]
        writer = csv.writer(sys.stdout, lineterminator='\n')
        writer.writerow(['port', 'starts', 'n', 'tracks', 'ships', 'matched_pct', 'method',
                         *(f'min{m}_m' for m in range(1, 6)), 'median5_m', 'change_low_m', 'change_high_m',
                         'ship_low_m', 'ship_high_m', 'change_without_top5_m'])
        for rows in pool.map(rows_of, jobs):
            writer.writerows(rows)


if __name__ == '__main__':
    main()
