"""Find similar past tracks with sliced transport, with and without the order of the positions.

Uses the February tables of study_data.py. PST is not a dependency of the project:
uv run --with sliced-transport python unraveled.py test
"""

import csv
import sys

import numpy as np
import sliced_transport as st

from forecast_data import observed_positions, split_segments
from study_data import load_february

PAST, FUTURE = 20, 15  # minutes
STEP = 600  # seconds between the starts of two windows
MAX_GAP = 180  # seconds between two reports
MIN_MOVE = 1000  # meters between the first and last past position
NEIGHBORS = 5
LIFT = 15  # meters per second of elapsed time, chosen on February 7-9
PORTS = 'New York', 'Los Angeles', 'Houston', 'Miami'
SPLITS = {'dev': (range(1, 7), range(7, 10)), 'test': (range(1, 10), range(11, 17))}


def windows(data):
    """Yield the segment number and the positions, one per minute, of moving vessels."""
    grid = 60 * np.arange(PAST + FUTURE + 1)
    for a in split_segments(data):
        t, xy = a[:, 0], observed_positions(a)
        for start in np.arange(np.ceil(t[0] / STEP) * STEP, t[-1] - grid[-1] + 1, STEP):
            first = np.searchsorted(t, start, side='right') - 1
            last = np.searchsorted(t, start + grid[-1])
            if np.diff(t[first:last+1]).max() > MAX_GAP:
                continue
            path = np.column_stack([np.interp(start + grid, t, axis) for axis in xy.T])
            if np.linalg.norm(path[PAST] - path[0]) >= MIN_MOVE:
                yield int(a[0, 1]), path


def collect(port, days):
    rows = [((day, segment), path) for day in days for segment, path in windows(load_february(port, day))]
    ids, paths = map(np.array, zip(*rows))
    return np.unique(ids, axis=0, return_inverse=True)[1].ravel(), paths


def lifted(past, third):
    return np.concatenate([past, np.broadcast_to(third, past.shape[:2])[..., None]], axis=2)


def sliced(past):
    """Vectors whose distance is the sliced Wasserstein distance. Tracks have equal numbers of positions."""
    return st.sliced_wasserstein_embedding(past, n_projections=64, n_quantiles=past.shape[1], rng=0)


def features(past):
    steps = np.linalg.norm(np.diff(past, axis=1), axis=2)
    sailed = np.cumsum(np.pad(steps, ((0, 0), (1, 0))), axis=1)
    return {'sliced, no order': sliced(past),
            'sliced, lifted by time': sliced(lifted(past, LIFT * 60 * np.arange(past.shape[1]))),
            'sliced, lifted by distance': sliced(lifted(past, sailed)),
            'position by position': past.reshape(len(past), -1)}


def nearest(history, query):
    norm = (history**2).sum(axis=1)
    parts = np.array_split(query, len(query) // 500 + 1)
    return np.vstack([np.argpartition(norm - 2 * q @ history.T, NEIGHBORS, axis=1)[:, :NEIGHBORS] for q in parts])


def intervals(segment, change, draws=2000):
    """95% interval of the mean change, resampling whole tracks."""
    total, count = np.bincount(segment, change), np.bincount(segment)
    pick = np.random.default_rng(0).integers(0, len(count), (draws, len(count)))
    return np.percentile(total[pick].sum(axis=1) / count[pick].sum(axis=1), [2.5, 97.5])


def compare(port, split):
    history, test = SPLITS[split]
    (_, old), (segment, new) = collect(port, history), collect(port, test)
    actual = new[:, -1] - new[:, PAST]
    errors = {'straight ahead': np.linalg.norm((new[:, PAST] - new[:, PAST-1]) * FUTURE - actual, axis=1)}
    opposite = {}
    course_old, course_new = (paths[:, PAST] - paths[:, 0] for paths in (old, new))
    past_old, past_new = features(old[:, :PAST+1]), features(new[:, :PAST+1])
    for method in past_old:
        k = nearest(past_old[method], past_new[method])
        opposite[method] = 100 * np.mean((course_old[k] * course_new[:, None]).sum(axis=2) < 0)
        forecast = np.median(old[k, -1] - old[k, PAST], axis=1)
        errors[method] = np.linalg.norm(forecast - actual, axis=1)
    for method, error in errors.items():
        low, high = intervals(segment, error - errors['position by position'])
        yield {'port': port, 'history': len(old), 'windows': len(new), 'tracks': segment.max() + 1, 'method': method,
               'opposite_pct': f'{opposite[method]:.1f}' if method in opposite else '',
               'median_m': f'{np.median(error):.0f}', 'mean_m': f'{error.mean():.0f}',
               'change_low_m': f'{low:.0f}', 'change_high_m': f'{high:.0f}'}


if __name__ == '__main__':
    split = sys.argv[1] if len(sys.argv) > 1 else 'dev'
    rows = [row for port in PORTS for row in compare(port, split)]
    writer = csv.DictWriter(sys.stdout, rows[0], lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
