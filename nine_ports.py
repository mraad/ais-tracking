"""Fixed-time forecasts and direction uncertainty for January 1–7, 2020."""
import argparse
import csv
from pathlib import Path

import numpy as np

from adaptive import moving
from direction_radius import calibrate
from engine import Settings, Tracker
from forecast_data import from_tracks, quantile_loss
from horizons import centers
from paths import MINUTES, library, observed_path, path_controls
from regions import BOXES, MIAMI, commercial_days

PORTS = {**BOXES, 'Miami': MIAMI,
         'New Orleans': (-90.25, 29.80, -89.90, 30.10),
         'Savannah': (-81.20, 31.95, -80.75, 32.20),
         'San Francisco': (-122.55, 37.65, -122.25, 37.90),
         'Norfolk': (-76.50, 36.80, -76.10, 37.10),
         'Seattle': (-122.52, 47.47, -122.30, 47.75)}
WINDOW = [('segment', int), ('day', int), ('type', int), ('cell', int, 2), ('angles', float, 4),
          ('matched', bool), ('errors', float, (3, 5))]
FIX = [('day', int), ('type', int), ('time', float), ('heading', float),
       ('prob', float), ('run', int)]


def angles(track, heading, cog):
    """Degrees clockwise from north. A slow filtered velocity has no reliable direction."""
    filtered = track.state.velocity
    return [heading if 0 <= heading < 360 else np.nan,
            cog if 0 <= cog < 360 else np.nan,
            np.degrees(np.arctan2(*track.velocity)) % 360,
            np.degrees(np.arctan2(*filtered)) % 360 if np.linalg.norm(filtered) >= 1 else np.nan]


def forecast(track):
    motion = track.state
    straight = track.point + MINUTES[:, None]*track.velocity
    kalman = motion.position + MINUTES[:, None]*motion.velocity
    proposal = track.paths()
    return np.stack([straight, kalman, centers(proposal)]), proposal.support > 0


def replay(settings, day, segment, number):
    extra, t, xy = segment
    track = Tracker(settings, t[0], xy[0], t[1], xy[1])
    windows, fixes = [], []
    for i in range(2, len(t)):
        event = track.observe(t[i], xy[i])
        heading, cog, kind = extra[i]
        prob = event.probabilities.max() if event.probabilities is not None else np.nan
        fixes.append((day, int(kind)//10, t[i], heading, prob, track.run))
        if i < 3 or not track.can_predict_path():
            continue
        truth = observed_path(t, xy, i)
        if truth is None:
            continue
        predictions, matched = forecast(track)
        errors = np.linalg.norm(predictions - truth, axis=2)
        windows.append((number, day, int(kind)//10, np.floor(track.point/2000),
                        angles(track, heading, cog), matched, errors))
    return windows, np.array(fixes, dtype=FIX)


def collect(folder):
    days = list(commercial_days(folder, PORTS, directions=True))
    for name in PORTS:
        history = [from_tracks(d[name]) for d in days[:3]]
        train = np.vstack(history)
        settings = Settings(train[moving(train)], library(history), np.ones((2, 2)),
                            path_controls(), np.array([False, True, True, True]))
        rows, fixes = [], []
        for day, data in enumerate(days[3:], 4):
            for segment in data[name]:
                windows, observations = replay(settings, day, segment, len(fixes))
                rows.extend(windows)
                fixes.append(observations)
        print(name, len(rows), flush=True)
        np.savez(Path('output') / f'nine_{name}.npz', windows=np.array(rows, dtype=WINDOW),
                 fixes=np.concatenate(fixes))


def groups(angles, threshold=5):
    """D and E compare one report field with displacement. F checks all six pairs."""
    i, j = np.triu_indices(4, 1)
    delta = np.abs((angles[:, i] - angles[:, j] + 180) % 360 - 180)
    gaps = np.column_stack((delta[:, 1], delta[:, 3], delta.max(axis=1)))
    return np.where(np.isnan(gaps), 2, gaps >= threshold).astype(int)


def radii(past, test):
    errors = past['errors']
    estimates = [np.broadcast_to(np.quantile(e, .95, axis=0), (len(test), 5))
                 for e in errors.transpose(1, 0, 2)]
    old, new = groups(past['angles']), groups(test['angles'])
    for keys, target in zip(old.T, new.T):
        table = calibrate(np.column_stack((keys, errors[:, 2])))
        estimates.append(table[2, target])
    local = estimates[-1].copy()
    cells = np.column_stack((past['cell'], old[:, 2]))
    targets = np.column_stack((test['cell'], new[:, 2]))
    sites, index, counts = np.unique(cells, axis=0, return_inverse=True, return_counts=True)
    used = np.zeros(len(test), bool)
    for k in np.flatnonzero(counts >= 100):
        mask = (targets == sites[k]).all(axis=1)
        local[mask] = np.quantile(errors[index == k, 2], .95, axis=0)
        used |= mask
    return np.stack([*estimates, local], axis=1), used


def subsets(day, kind):
    yield 'All', np.ones(len(day), bool)
    for label, mask in [('Jan6', day == 6), ('Jan7', day == 7),
                        ('Cargo', kind == 7), ('Tanker', kind == 8)]:
        if mask.any():
            yield label, mask


def alert_scores(fixes):
    threshold = np.quantile(fixes['prob'][(fixes['day'] < 6) & (fixes['run'] >= 4)], .95)
    a = fixes[fixes['day'] >= 6]
    high = a['prob'] >= threshold
    eligible = a['run'] >= 4
    onset = eligible & high & ~np.r_[False, high[:-1]]
    h = a['heading']
    valid = (h >= 0) & (h < 360)
    change = np.abs((np.diff(h) + 180) % 360 - 180)
    delay = np.full(len(a), np.nan)
    for i in np.flatnonzero(eligible[:-2]):
        # Each segment starts at run 0 or 1. Require two more consecutive updates.
        if (a['run'][i+2] == a['run'][i]+2 and valid[i-2:i+1].all()
                and change[i-2] < 5 <= change[i-1]):
            hits = np.flatnonzero(onset[i:i+3])
            delay[i] = a['time'][i+hits[0]] - a['time'][i] if len(hits) else np.inf
    for label, mask in subsets(a['day'], a['type']):
        checks = (eligible & mask).sum()
        if not checks:
            continue
        hits = delay[mask & np.isfinite(delay)]
        events = (mask & ~np.isnan(delay)).sum()
        count = onset[mask].sum()
        yield (label, round(threshold, 6), checks, count, round(100*count/checks, 3),
               events, len(hits), round(hits.mean(), 2) if len(hits) else '')


def scores(test, radius, local):
    splits = list(subsets(test['day'], test['type']))
    splits.extend([('Matched', test['matched']), ('Unmatched', ~test['matched'])])
    for label, mask in splits:
        if not mask.any():
            continue
        for k, method in enumerate('ABCDEFG'):
            error = test['errors'][mask, min(k, 2)]
            r = radius[mask, k]
            metrics = np.stack([error.mean(0), np.median(error, axis=0),
                                np.sqrt((error**2).mean(0)), 100*(error <= r).mean(0),
                                r.mean(0), quantile_loss(r-error).mean(0)], axis=1)
            for lead, values in zip(MINUTES, metrics):
                yield (label, method, lead, len(error), local[mask].sum() if k == 6 else 0,
                       *values.round(4))


def intervals(test, radius):
    """Resample entire segments within each test day. Compare paired 300 s scores."""
    rng = np.random.default_rng(42)
    error = test['errors'][:, :, -1]
    loss = quantile_loss(radius[:, 2:, -1] - error[:, 2:3])
    delta = np.column_stack((error[:, 2]-error[:, 0], loss[:, 1:]-loss[:, :1], np.ones(len(test))))
    draws = np.zeros((2000, delta.shape[1]))
    for day in (6, 7):
        mask = test['day'] == day
        segments, ids = np.unique(test['segment'][mask], return_inverse=True)
        sums = np.zeros((len(segments), delta.shape[1]))
        np.add.at(sums, ids, delta[mask])
        picks = rng.integers(len(segments), size=(len(draws), len(segments)))
        draws += sums[picks].sum(axis=1)
    bounds = np.quantile(draws[:, :-1]/draws[:, -1:], [.025, .975], axis=0)
    for key, mean, limits in zip(('C-A_error', 'D-C_loss', 'E-C_loss', 'F-C_loss', 'G-C_loss'),
                                 delta[:, :-1].mean(axis=0), bounds.T):
        yield key, round(mean, 4), *limits.round(4)


def sensitivity(past, test):
    """Compare fixed cuts on the same endpoint errors. Do not select a cut here."""
    errors = past['errors'][:, 2, -1]
    target = test['errors'][:, 2, -1]
    for threshold in (2.5, 5, 10):
        old = groups(past['angles'], threshold)
        new = groups(test['angles'], threshold)
        for k, method in enumerate('DEF'):
            table = calibrate(np.column_stack((old[:, k], errors)))
            radius = table[2, new[:, k], 0]
            diff = radius - target
            yield (method, threshold, len(target), (new[:, k] == 1).sum(),
                   round(100*(diff >= 0).mean(), 4), round(quantile_loss(diff).mean(), 4))


def report():
    forecasts, alerts, inventory = [], [], []
    pooled, sizes, cells = [], [], []
    bounds, cuts = [], []
    for name in PORTS:
        with np.load(Path('output') / f'nine_{name}.npz') as data:
            rows = data['windows']
            alerts.extend((name, *row) for row in alert_scores(data['fixes']))
        past, test = rows[rows['day'] < 6], rows[rows['day'] >= 6]
        radius, used = radii(past, test)
        cuts.extend((name, *row) for row in sensitivity(past, test))
        bounds.extend((name, *row) for row in intervals(test, radius))
        forecasts.extend((name, *row) for row in scores(test, radius, used))
        pooled.append(test)
        sizes.append(radius)
        cells.append(used)
        for part, a in [('Calibration', past), ('Test', test)]:
            counts = [n for key in groups(a['angles']).T for n in np.bincount(key, minlength=3)]
            inventory.append((name, part, len(a), a['matched'].sum(), *counts))
    forecasts.extend(('All', *row) for row in scores(np.concatenate(pooled),
                                                     np.concatenate(sizes), np.concatenate(cells)))
    for file, fields, rows in [
        ('nine-ports', 'port subset method lead_s n local_n mean_m median_m rmse_m coverage_pct radius_m loss_m', forecasts),
        ('nine-thresholds', 'port method degrees n high_n coverage_pct loss_m', cuts),
        ('nine-intervals', 'port comparison mean_m lower_m upper_m', bounds),
        ('nine-alerts', 'port subset threshold checks alerts pct events hits delay_s', alerts),
        ('nine-groups', 'port split n matched D_low D_high D_missing E_low E_high E_missing F_low F_high F_missing', inventory),
    ]:
        with Path(f'docs/{file}.csv').open('w', newline='') as out:
            writer = csv.writer(out, lineterminator='\n')
            writer.writerow(fields.split())
            writer.writerows(rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('csv_folder', type=Path)
    args = parser.parse_args()
    Path('output').mkdir(exist_ok=True)
    collect(args.csv_folder)
    report()
