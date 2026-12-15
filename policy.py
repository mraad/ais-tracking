"""Update forecast radii daily. Use prior path performance to select MPPI."""

from pathlib import Path

import numpy as np

from forecast_data import quantile_loss
from paths import (MINUTES, corrected, library, moving, plan, score, path_controls,
                   supported_branches, windows)
from regions import BOXES


def scales(days):
    """Use normalized errors from completed days only, by motion class."""
    a = np.vstack(days)
    return np.array([np.quantile(a[a[:, 0] == flag, 1], .95) for flag in (0, 1)])


def interval_scores(data, factors):
    radius = factors[data[:, 0].astype(int)] * data[:, 2]
    error = data[:, 1] * data[:, 2]
    loss = quantile_loss(radius - error)
    return np.column_stack((error <= radius, radius, loss))


def route_scores(history, data, controls):
    rows = []
    for _, pos, v, truth in windows(data):
        match = supported_branches(history, pos, v)
        straight = score((MINUTES[:, None] * v)[None], np.ones(1), truth)[0]
        if match is None:
            rows.append((0, straight, straight))
            continue
        routes, prob, count = match
        planned, _ = plan(v, routes, controls)
        energy = score(planned, prob, truth)[0]
        rows.append((count, straight, energy))
    return np.array(rows).reshape(-1, 3)


def support(count):
    return np.searchsorted([1, 2, 5], count, side='right')


def reliable(days):
    """Require at least 50 matched examples and a win on two prior days."""
    allow = np.zeros(4, bool)
    for k in range(1, 4):
        groups = [a[support(a[:, 0]) == k] for a in days]
        wins = sum(len(g) > 0 and g[:, 2].mean() < g[:, 1].mean() for g in groups)
        pool = np.vstack(groups)
        allow[k] = len(pool) >= 50 and wins >= 2 and pool[:, 2].mean() < pool[:, 1].mean()
    return allow


def eligible(count, allow):
    return (count > 0) & allow[support(count)]


def experimental_release(mapped, updates, high):
    """Flag a comparison for replay. Never discard either forecast."""
    return mapped and updates > 3 and high


def predict(history, pos, v, controls, allow):
    """Return the selected paths and probabilities without computing unused rollouts."""
    match = supported_branches(history, pos, v)
    if match is None or not eligible(match[2], allow):
        return (MINUTES[:, None] * v)[None], np.ones(1)
    routes, prob, _ = match
    return plan(v, routes, controls)[0], prob


def run(name, fit, later, first_day=12):
    train = np.vstack(fit[:2])
    history = library(fit)
    controls = path_controls()

    def errors(a):
        return np.column_stack((moving(a), corrected(train, a), a[:, 6]))

    original = scales([errors(a) for a in fit[2:]])
    recent = [errors(a) for a in later[:3]]
    validation = [route_scores(history, a, controls) for a in later[:3]]
    allow = reliable(validation)
    report = [name, f'Use MPPI for 1, 2–4, 5+ segments: {allow[1:].tolist()}']
    intervals, paths = [], []
    for day, data in enumerate(later[3:], first_day):
        updated = scales(recent[-3:])
        values = errors(data)
        intervals.append(np.column_stack((values[:,0], interval_scores(values, original),
                                          interval_scores(values, updated))))
        recent.append(values)
        rows = route_scores(history, data, controls)
        use = eligible(rows[:, 0], allow)
        selected = np.where(use, rows[:, 2], rows[:, 1])
        paths.append(np.column_stack((rows, use, selected)))
        report.append(f'Day {day}: slow/moving multipliers {updated[0]:.3f}/{updated[1]:.3f}, '
                      f'MPPI selected {use.sum()}/{len(rows)}')
    data = np.vstack(intervals)
    for group, a in [('Overall', data), ('Slow', data[data[:,0]==0]), ('Moving', data[data[:,0]==1])]:
        if len(a):
            _, c, r, loss, new_c, new_r, new_loss = a.mean(0)
            report.append(f'{group} ({len(a)}): coverage {c:.2%} -> {new_c:.2%}, '
                          f'radius {r:.2f} -> {new_r:.2f} m, loss {loss:.3f} -> {new_loss:.3f} m')
    scores = np.vstack(paths)
    for group, a in [('All', scores), ('Matched', scores[scores[:,0]>0]),
                     ('Fallback on matches', scores[(scores[:,0]>0) & (scores[:,3]==0)])]:
        if len(a):
            _, straight, baseline, _, selected = a.mean(0)
            report.append(f'{group} ({len(a)}): straight {straight:.2f}, MPPI policy {baseline:.2f}, '
                          f'selected {selected:.2f} m')
    return report


def load_miami_2009(day):
    return np.load(f'output/study_miami_{day}.npy')


def load(name, year, day):
    """Legacy Miami calls always use January 2009 regardless of year."""
    if name == 'Miami':
        return load_miami_2009(day)
    with np.load(f'output/study_{year}_{day}.npz') as data:
        return data[name]


def load_history(name, day):
    return load_miami_2009(day) if name == 'Miami' else load(name, 2020, day)


if __name__ == '__main__':
    report = []
    for name in [*BOXES, 'Miami']:
        fit = [load_history(name, d) for d in range(1, 6)]
        later = [load_miami_2009(d) if name == 'Miami' else load(name, 2023, d)
                 for d in range(9, 15)]
        lines = run(name, fit, later)
        print(*lines, sep='\n', flush=True)
        report.extend(lines)
    Path('docs/policy.txt').write_text('\n'.join(report)+'\n')
