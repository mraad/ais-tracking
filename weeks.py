"""Compare two weeks of traffic, with each unraveled track as one point, and measure which planted changes are found.

Uses the February tables of study_data.py. PST is not a dependency of the project:
uv run --with sliced-transport python weeks.py
"""

import csv
import sys
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations

import numpy as np
import sliced_transport as st

from study_data import load_february
from unraveled import PORTS, windows

DAYS = 14  # February 1-14, 2023: two weeks from Wednesday to Tuesday
CELL = 1000  # meters
COURSES = 8
SPLITS = 400  # random halves of the days used to measure detection
SHARES = .1, .2, .4  # of the northbound tracks, sailed southbound along the same positions
SHIFTS = 50, 100, 200  # meters to starboard, for all tracks
LOSSES = .1, .2, .4  # of the vessel tracks in the northern half of the traffic


def day_tracks(port, day):
    ids, paths = zip(*windows(load_february(port, day)))
    return np.array(ids), np.array(paths)


def reverse(ids, paths, share, rng):
    """Reverse a share of the vessel tracks that end farther north. The set of positions stays the same."""
    turned = np.unique(ids)[rng.random(len(np.unique(ids))) < share]
    chosen = np.isin(ids, turned) & (paths[:, -1, 1] > paths[:, 0, 1])
    return np.where(chosen[:, None, None], paths[:, ::-1], paths)


def shift(paths, meters):
    course = paths[:, -1] - paths[:, 0]
    length = np.linalg.norm(course, axis=1)[:, None]
    right = np.column_stack((course[:, 1], -course[:, 0]))
    # A vessel back at its start has no course and stays in place.
    return paths + meters * np.divide(right, length, out=np.zeros_like(right), where=length > 0)[:, None]


def thin(ids, paths, share, middle, rng):
    lost = np.unique(ids)[rng.random(len(np.unique(ids))) < share]
    return paths[~(np.isin(ids, lost) & (paths[:, :, 1].mean(axis=1) > middle))]


def shares(days, courses):
    """Share of the positions of each day in each grid cell, and in each sector of course if there are several."""
    codes = []
    for paths in days:
        cell = np.floor(paths[:, :-1] / CELL).astype(int)
        step = np.diff(paths, axis=1)
        sector = np.floor(np.arctan2(step[..., 0], step[..., 1]) / (2*np.pi) * courses + .5).astype(int) % courses
        codes.append(np.concatenate([cell, sector[..., None]], axis=2).reshape(-1, 3))
    code = np.unique(np.vstack(codes), axis=0, return_inverse=True)[1].ravel()
    return np.array([np.bincount(c, minlength=code.max() + 1) / len(c)
                     for c in np.split(code, np.cumsum([len(c) for c in codes])[:-1])])


def sliced(clouds):
    # One cloud at a time saves memory. The integer seed repeats the directions.
    return np.vstack([st.sliced_wasserstein_embedding([c], n_projections=300, n_quantiles=200, rng=0) for c in clouds])


METHODS = {'sliced, positions': lambda days: sliced([p.reshape(-1, 2) for p in days]),
           'sliced, unraveled tracks': lambda days: sliced([p.reshape(len(p), -1) / np.sqrt(p.shape[1]) for p in days]),
           'grid': lambda days: shares(days, 1),
           'grid and course': lambda days: shares(days, COURSES)}


def squared(vectors):
    norm = (vectors**2).sum(axis=1)
    return np.maximum(norm[:, None] + norm - 2 * vectors @ vectors.T, 0)


def halves(n):
    """All ways to divide n days in two equal groups, as rows of +1 and -1."""
    signs = -np.ones((len(list(combinations(range(n), n//2))), n))
    for row, chosen in zip(signs, combinations(range(n), n//2)):
        row[list(chosen)] = 1
    return signs


def p_value(d2, signs, group):
    """Share of the divisions that separate the days at least as well as ``group``."""
    spread = np.einsum('ri,ij,rj->r', signs, d2, signs, optimize=True)
    return np.mean(spread <= group @ d2 @ group + 1e-9 * d2.sum())


def compare(port):
    rng = np.random.default_rng(0)
    signs = halves(DAYS)
    weeks = np.repeat([1, -1], DAYS//2)
    picks = signs[rng.choice(len(signs), SPLITS, replace=False)]
    ids, plain = zip(*(day_tracks(port, day) for day in range(1, DAYS+1)))
    middle = np.median(np.concatenate([p[:, :, 1].ravel() for p in plain]))
    planted = {('none', 0): plain}
    planted |= {('northbound reversed', s): [reverse(i, p, s, rng) for i, p in zip(ids, plain)] for s in SHARES}
    planted |= {('moved to starboard (m)', m): [shift(p, m) for p in plain] for m in SHIFTS}
    planted |= {('lost in the north', s): [thin(i, p, s, middle, rng) for i, p in zip(ids, plain)] for s in LOSSES}
    tracks, count = ([sum(week) for week in (n[:7], n[7:])]
                     for n in ([len(np.unique(i)) for i in ids], [len(p) for p in plain]))
    rows = []
    for method, vectors in METHODS.items():
        d2 = squared(vectors([paths for days in planted.values() for paths in days]))
        for k, (change, amount) in enumerate(planted):
            found = []
            for group in picks:
                # Days of the second group carry the change.
                at = np.arange(DAYS) + np.where(group < 0, k*DAYS, 0)
                found.append(p_value(d2[np.ix_(at, at)], signs, group) <= .05)
            p = f'{p_value(d2[:DAYS, :DAYS], signs, weeks):.3f}' if k == 0 else ''
            rows.append([port, *tracks, *count, method, change, amount, p, f'{100*np.mean(found):.1f}'])
    return rows


def main():
    writer = csv.writer(sys.stdout, lineterminator='\n')
    writer.writerow(['port', 'tracks_week_1', 'tracks_week_2', 'windows_week_1', 'windows_week_2',
                     'method', 'change', 'amount', 'p_value', 'detected_pct'])
    with ProcessPoolExecutor(len(PORTS)) as pool:
        for rows in pool.map(compare, PORTS):
            writer.writerows(rows)


if __name__ == '__main__':
    main()
