"""January 1–2 calibration and fixed January 3–5 forecast comparison."""

from pathlib import Path

import numpy as np

from harbor import extract
from tracking import R95, innovations


def split_segments(data):
    return np.split(data, np.flatnonzero(np.diff(data[:, 1])) + 1)


def observed_positions(a):
    """Recover observed east and north in meters from standardized errors."""
    return a[:, 2:4] + a[:, 6:7] * a[:, 7:9]


def quantile_loss(difference):
    """95th percentile loss for radius minus observed error, in meters."""
    return np.where(difference >= 0, .05, -.95) * difference


def forecasts(day):
    return from_tracks(extract(20, day))


def from_tracks(tracks):
    rows = []
    for segment, (_, t, xy) in enumerate(tracks):
        pred, sd, z = innovations(t, xy, sigma=5, q=.002)
        dt = np.diff(t)
        velocity = np.diff(xy[:-1], axis=0) / dt[:-1, None]
        linear = xy[1:-1] + velocity * dt[1:, None]
        rows.append(np.column_stack((t[2:], np.full(len(sd), segment), pred, velocity, sd,
                                     z, np.linalg.norm(xy[2:] - linear, axis=1))))
    return np.vstack(rows) if rows else np.empty((0, 10))


def day_data(day):
    # Keep the expensive archive scan out of repeated model comparisons.
    archive = Path(f'output/AIS_2023_01_{day:02}.zip')
    cache = archive.with_suffix('.npy')
    sources = [archive, Path(__file__), Path('harbor.py'), Path('tracking.py')]
    if not cache.exists() or any(p.stat().st_mtime > cache.stat().st_mtime for p in sources):
        np.save(cache, forecasts(day))
    return np.load(cache)
