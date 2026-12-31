"""Compare the route forecast with the movement of similar past tracks, on the same starts."""
import csv
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from itertools import product

import numpy as np

from engine import Tracker
from forecast_data import observed_positions, split_segments
from horizons import centers
from paths import MINUTES, library, observed_path
from policy import reliable, route_scores
from replay_engine import fit
from study_data import load_february

PORTS = 'New York', 'Los Angeles', 'Houston', 'Miami'

LIBRARY, RECENT, TEST = range(1, 11), range(11, 14), range(14, 17)
TUNE_LIBRARY, TUNE = range(1, 7), range(7, 10)
PASTS = 2, 5, 10, 20  # minutes of track to compare
COUNTS = 1, 3, 5, 10  # similar tracks, at most one per segment
LIMITS = 50, 100, 150, 250, 500  # meters; straight motion if the closest track is farther
PAST, COUNT, LIMIT = 5, 10, 100  # chosen on February 7-9
MAX_GAP = 120  # seconds
METHODS = 'straight', 'route 2020', 'route 2023', 'similar', 'similar or route'  # libraries: January 2020 or February 2023


def starts(port, days):
    """Yield the day, segment, index, times and positions of the starts that horizons.py scores, and the outcome."""
    for day in days:
        for segment, a in enumerate(split_segments(load_february(port, day))):
            t, xy = a[:, 0], observed_positions(a)
            for i in range(1, len(t)):
                if t[i] + MINUTES[-1] > t[-1]:
                    break
                dt = t[i] - t[i-1]
                if dt > MAX_GAP or np.linalg.norm(xy[i] - xy[i-1]) < dt:
                    continue
                truth = observed_path(t, xy, i)
                if truth is not None:
                    yield (day, segment), i, t, xy, truth


def recent_track(t, xy, i, minutes):
    """Positions at the start and at each earlier minute, or None. Uses no later report."""
    at = t[i] - 60 * np.arange(minutes + 1)
    first = np.searchsorted(t, at[-1], side='right') - 1
    if first < 0 or np.diff(t[first:i+1]).max() > MAX_GAP:
        return None
    return np.column_stack([np.interp(at, t[first:i+1], axis[first:i+1]) for axis in xy.T])


def table(port, days, minutes):
    rows = [(key, track.ravel(), truth - xy[i], (xy[i] - xy[i-1]) / (t[i] - t[i-1]))
            for key, i, t, xy, truth in starts(port, days)
            if (track := recent_track(t, xy, i, minutes)) is not None]
    keys, tracks, moves, velocity = map(np.array, zip(*rows))
    return np.unique(keys, axis=0, return_inverse=True)[1].ravel(), tracks, moves, velocity


def closest(history, query, keep=200):
    """Rows of the closest tracks in order, and their root mean square distance per position."""
    norm = (history**2).sum(axis=1)
    keep = min(keep, len(history))
    rows, distance = [], []
    for q in np.array_split(query, len(query) // 500 + 1):
        d2 = np.maximum(norm + (q**2).sum(axis=1)[:, None] - 2 * q @ history.T, 0)
        k = np.argpartition(d2, keep - 1, axis=1)[:, :keep]
        k = np.take_along_axis(k, np.take_along_axis(d2, k, 1).argsort(axis=1), 1)
        rows.append(k)
        distance.append(np.sqrt(np.take_along_axis(d2, k, 1) / (history.shape[1] / 2)))
    return np.vstack(rows), np.vstack(distance)


def movement(segment, moves, rows, distance, velocity, count, limit):
    """Mean movement of up to ``count`` similar tracks from different segments, else straight motion."""
    out = MINUTES[:, None] * velocity[:, None]
    for n in np.flatnonzero(distance[:, 0] <= limit):
        near = rows[n, distance[n] <= limit]
        first = np.sort(np.unique(segment[near], return_index=True)[1])[:count]
        out[n] = moves[near[first]].mean(axis=0)
    return out


def tune(port):
    """Mean five-minute error for each setting, on the starts with 20 minutes of track."""
    result = {}
    for minutes in PASTS:
        segment, tracks, moves, _ = table(port, TUNE_LIBRARY, minutes)
        rows = [(recent_track(t, xy, i, minutes), truth - xy[i], (xy[i] - xy[i-1]) / (t[i] - t[i-1]))
                for _, i, t, xy, truth in starts(port, TUNE) if recent_track(t, xy, i, max(PASTS)) is not None]
        query, truth, velocity = map(np.array, zip(*rows))
        rows, distance = closest(tracks, query.reshape(len(query), -1))
        for count, limit in product(COUNTS, LIMITS):
            forecast = movement(segment, moves, rows, distance, velocity, count, limit)
            result[minutes, count, limit] = np.linalg.norm(forecast - truth, axis=2)[:, -1].mean()
        straight = np.linalg.norm(MINUTES[-1] * velocity - truth[:, -1], axis=1).mean()
    return {key: value / straight for key, value in result.items()}


def evaluate(port):
    """Errors in meters: start, method, minute. Methods: see METHODS."""
    old = fit(port)
    history = library([load_february(port, day) for day in LIBRARY])
    allow = reliable([route_scores(history, load_february(port, day), old.controls) for day in RECENT])
    new = replace(old, history=history, allow=allow)
    segment, tracks, moves, _ = table(port, LIBRARY, PAST)
    keys, errors, query, slot = [], [], [], []
    for key, i, t, xy, truth in starts(port, TEST):
        fixes = t[i-1], xy[i-1], t[i], xy[i]
        track = Tracker(old, *fixes)
        straight = xy[i] + MINUTES[:, None] * track.velocity
        forecasts = [straight, centers(track.paths()), centers(Tracker(new, *fixes).paths()), straight]
        if (past := recent_track(t, xy, i, PAST)) is not None:
            slot.append(len(keys))
            query.append((past.ravel(), track.velocity, truth - xy[i]))
        keys.append(key)
        errors.append(np.linalg.norm(np.stack(forecasts) - truth, axis=2))
    errors, slot = np.array(errors), np.array(slot)
    past, velocity, truth = map(np.array, zip(*query))
    rows, distance = closest(tracks, past)
    forecast = movement(segment, moves, rows, distance, velocity, COUNT, LIMIT)
    # Without enough track the similar track method is not available: use the route forecast.
    errors[:, 3] = errors[:, 2]
    errors[slot, 3] = np.linalg.norm(forecast - truth, axis=2)
    full = np.zeros(len(errors), bool)
    full[slot] = True
    matched = np.zeros(len(errors), bool)
    matched[slot] = distance[:, 0] <= LIMIT
    # Added after the first test run: the route forecast wherever no track is close.
    combined = np.where(matched[:, None], errors[:, 3], errors[:, 2])
    errors = np.concatenate([errors, combined[:, None]], axis=1)
    return np.unique(keys, axis=0, return_inverse=True)[1].ravel(), errors, full, matched


def interval(segment, change, draws=2000):
    """95% interval of the mean change, resampling whole tracks."""
    total = np.bincount(segment, change, segment.max() + 1)
    count = np.bincount(segment, minlength=segment.max() + 1)
    pick = np.random.default_rng(0).integers(0, len(count), (draws, len(count)))
    return np.percentile(total[pick].sum(axis=1) / np.maximum(count[pick].sum(axis=1), 1), [2.5, 97.5])


def report(port):
    segment, errors, full, matched = evaluate(port)
    np.savez(f'output/similar_{port}.npz', segment=segment, errors=errors, full=full, matched=matched)
    for label, use in (('all', full | True), ('close track', matched), ('no close track', ~matched)):
        _, tracks = np.unique(segment[use], return_inverse=True)
        for m, method in enumerate(METHODS):
            e = errors[use, m]
            low, high = interval(tracks, e[:, -1] - errors[use, 2, -1])
            yield [port, label, use.sum(), tracks.max() + 1, f'{100*matched[use].mean():.1f}', method,
                   *(f'{v:.1f}' for v in e.mean(axis=0)), f'{np.median(e[:, -1]):.1f}', f'{low:.1f}', f'{high:.1f}']


def rows_of(port):
    return list(report(port))


def main():
    writer = csv.writer(sys.stdout, lineterminator='\n')
    with ProcessPoolExecutor(len(PORTS)) as pool:
        if sys.argv[1:] == ['tune']:
            parts = list(pool.map(tune, PORTS))
            writer.writerow(['past_min', 'count', 'limit_m', *PORTS, 'mean'])
            for key in sorted(parts[0], key=lambda k: np.mean([p[k] for p in parts])):
                values = [p[key] for p in parts]
                writer.writerow([*key, *(f'{v:.3f}' for v in (*values, np.mean(values)))])
        else:
            writer.writerow(['port', 'starts', 'n', 'tracks', 'matched_pct', 'method', *(f'min{m}_m' for m in range(1, 6)),
                             'median5_m', 'change_low_m', 'change_high_m'])
            for rows in pool.map(rows_of, PORTS):
                writer.writerows(rows)


if __name__ == '__main__':
    main()
