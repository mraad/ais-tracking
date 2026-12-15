"""February 2023 replication with frozen historical routes and three-day calibration."""

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from forecast_data import quantile_loss
from paths import corrected, moving
from study_data import load_february
from policy import BOXES, load_history, run


def previous_groups(a):
    """Forecast context available before the next position arrives."""
    motion = moving(a).astype(int)
    previous = np.r_[0, np.linalg.norm(a[:-1, 7:9], axis=1)]
    previous[np.r_[True, np.diff(a[:, 1]) != 0]] = 0
    return np.column_stack((motion, previous >= 2))


def strata(a, *, previous_only=False):
    groups = previous_groups(a)
    motion = groups[:, 0]
    if previous_only:
        return {'Motion': motion[:, None], 'Previous error': groups}
    speed = np.linalg.norm(a[:, 4:6], axis=1)
    return {
        'Motion': motion[:, None],
        'Speed': np.digitize(speed, [1, 3, 7])[:, None],
        'Interval': np.column_stack((motion, a[:, 12] > 90)),
        'Type': np.column_stack((motion, a[:, 11] // 10)),
        'Location': np.column_stack((motion, np.floor(a[:, 2:4]/2000))),
        'Previous error': groups,
    }


def factors(fit, errors, target, fallback):
    """Estimate each group's scale from at least 100 completed forecasts."""
    groups, ids = np.unique(np.vstack((fit, target)), axis=0, return_inverse=True)
    past, current = ids[:len(fit)], ids[len(fit):]
    scale = np.full(len(groups), np.nan)
    for k in np.flatnonzero(np.bincount(past) >= 100):
        scale[k] = np.quantile(errors[past == k], .95)
    return np.where(np.isnan(scale[current]), fallback, scale[current])


def error_scales(keys, errors):
    """Fit a 95th percentile by speed and previous error with sparse-group fallback."""
    groups = np.array([[0,0], [0,1], [1,0], [1,1]])
    pooled = np.full(4, np.quantile(errors, .95))
    base = factors(keys[:, :1], errors, groups[:, :1], pooled)
    return factors(keys, errors, groups, base).reshape(2, 2)


def daily_scores(train, later, *, previous_only=False):
    errors = [corrected(train, a) for a in later]
    keys = [strata(a, previous_only=previous_only) for a in later]
    scores = {name: [] for name in keys[0]}
    for i in range(3, len(later)):
        sd = later[i][:, 6]
        prior = np.concatenate(errors[i-3:i])
        fallback = np.full(len(sd), np.quantile(prior, .95))
        for name in scores:
            past = np.vstack([k[name] for k in keys[i-3:i]])
            scale = factors(past, prior, keys[i][name], fallback)
            if name == 'Motion':
                fallback = scale
            difference = (scale-errors[i]) * sd
            loss = quantile_loss(difference)
            scores[name].append(np.column_stack((difference >= 0, scale*sd, loss)))
    return scores


def evaluate(train, later):
    lines = []
    for name, days in daily_scores(train, later).items():
        cover, radius, loss = np.vstack(days).mean(axis=0)
        lines.append(f'{name}: coverage {cover:.2%}, radius {radius:.2f} m, loss {loss:.3f} m')
    return lines


def region(name):
    fit = [load_history(name, day) for day in range(1, 6)]
    later = [load_february(name, day) for day in range(1, 7)]
    lines = run(name, fit, later, first_day=4)
    lines.extend(evaluate(np.vstack(fit[:2]), later))
    return '\n'.join(lines)


if __name__ == '__main__':
    with ProcessPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(region, [*BOXES, 'Miami']))
    report = '\n\n'.join(results)
    print(report)
    Path('docs/february.txt').write_text(report+'\n')
