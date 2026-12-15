"""Five-minute route alternatives and one-step uncertainty on fresh dates."""

from pathlib import Path

import numpy as np

from adaptive import guidance, moving, neighbors, smooth_noise, weights
from forecast_data import day_data, observed_positions, split_segments

MINUTES = np.arange(1, 6) * 60


def path_controls(seed=42):
    return smooth_noise(len(MINUTES), seed) * [np.deg2rad(8), .25]


def corrected(train, data):
    goal, _ = guidance(train, data)
    return np.linalg.norm(data[:, 7:9] - goal, axis=1)


def calibration(train, data):
    errors = corrected(train, data)
    motion = moving(data)
    return np.array([np.quantile(errors[motion == flag], .95) for flag in (False, True)])


def observed_path(t, xy, i):
    end = np.searchsorted(t, t[i] + MINUTES[-1])
    if end == len(t) or np.diff(t[i-1:end+1]).max() > 120:
        return None
    return np.column_stack([np.interp(t[i] + MINUTES, t[i:end+1], axis[i:end+1])
                            for axis in xy.T])


def windows(data):
    """Yield observed starts, past velocities and evaluation paths, within segments."""
    for a in split_segments(data):
        t = a[:, 0]
        xy = observed_positions(a)
        for i in range(1, len(a)):
            if t[-1] < t[i] + MINUTES[-1]:
                break
            v = (xy[i] - xy[i-1]) / (t[i] - t[i-1])
            if np.linalg.norm(v) < 1:
                continue
            path = observed_path(t, xy, i)
            if path is None:
                continue
            yield int(a[i, 1]), xy[i], v, path - xy[i]


def library(days):
    rows = [((day, segment), pos, v, path) for day, data in enumerate(days)
            for segment, pos, v, path in windows(data)]
    if not rows:
        return np.empty(0, int), np.empty((0, 2)), np.empty((0, 2)), np.empty((0, 5, 2))
    ids, pos, v, paths = map(np.array, zip(*rows))
    return np.unique(ids, axis=0, return_inverse=True)[1], pos, v, paths


def lateral_class(endpoints, v):
    normal = np.array([-v[1], v[0]]) / np.linalg.norm(v)
    return np.digitize(endpoints @ normal, [-150, 150])


def supported_branches(history, pos, v):
    """Keep one historical example per segment before grouping by lateral offset."""
    ids, origins, velocity, paths = history
    order = neighbors(origins, velocity, pos, v)
    if not len(order):
        return None
    chosen = order[np.unique(ids[order], return_index=True)[1]]
    examples = paths[chosen]
    side = lateral_class(examples[:, -1], v)
    labels, counts = np.unique(side, return_counts=True)
    routes = np.array([examples[side == k].mean(axis=0) for k in labels])
    return routes, counts / counts.sum(), len(chosen)


def branches(history, pos, v):
    match = supported_branches(history, pos, v)
    return None if match is None else match[:2]


def integrate(v, controls):
    """Integrate heading changes (radians) and speed changes (m/s) per minute."""
    change = np.cumsum(controls, axis=-2)
    heading = np.arctan2(v[1], v[0]) + change[..., 0]
    speed = np.maximum(0, np.linalg.norm(v) + change[..., 1])
    step = 60 * speed[..., None] * np.stack((np.cos(heading), np.sin(heading)), axis=-1)
    return np.cumsum(step, axis=-2)


def _candidates(v, routes, controls):
    samples = integrate(v, controls)
    cost = np.sum(((samples[None] - routes[:, None]) / 100)**2, axis=(2, 3)) / 2
    return samples, cost


def _weighted_plan(v, controls, cost):
    w = weights(cost, 1.)
    mean = (w @ controls.reshape(len(controls), -1)).reshape(len(cost), len(MINUTES), 2)
    return integrate(v, mean), 1 / (w**2).sum(axis=1)


def plan(v, routes, controls, penalty=None):
    samples, cost = _candidates(v, routes, controls)
    if penalty is not None:
        cost += penalty(samples)
    return _weighted_plan(v, controls, cost)


def paired_plans(v, routes, controls, penalty):
    """Use the same candidate trajectories for both cost functions."""
    samples, cost = _candidates(v, routes, controls)
    free, _ = _weighted_plan(v, controls, cost)
    cost += penalty(samples)
    biased, _ = _weighted_plan(v, controls, cost)
    return free, biased


def score(paths, prob, actual):
    """Energy score uses the RMS distance across the five forecast times."""
    def distance(delta):
        return np.sqrt(np.sum(delta**2, axis=-1).mean(axis=-1))

    spread = distance(paths[:, None] - paths[None])
    energy = prob @ distance(paths - actual) - .5 * prob @ spread @ prob
    center = np.average(paths, axis=0, weights=prob)
    return energy, np.linalg.norm(center[-1] - actual[-1])


def five_minutes(history, test, controls):
    available = 0
    results = []
    example = None
    for _, pos, v, truth in windows(test):
        available += 1
        match = branches(history, pos, v)
        if match is None:
            continue
        routes, prob = match
        planned, ess = plan(v, routes, controls)
        straight = MINUTES[:, None] * v
        center = np.average(routes, axis=0, weights=prob)
        halfway = (straight + routes) / 2
        scores = [score(straight[None], np.ones(1), truth), score(center[None], np.ones(1), truth),
                  score(routes, prob, truth), score(halfway, prob, truth), score(planned, prob, truth)]
        results.append([len(routes), ess.min(), *np.ravel(scores)])
        if len(routes) == 3 and example is None:
            example = (straight, routes, planned, truth, prob)
    return available, np.array(results).reshape(-1, 12), example


def summary(rows):
    lines = []
    for label, group in [('Matched', rows), ('Multiple branches', rows[rows[:, 0] > 1])]:
        if not len(group):
            lines.append(f'{label}: none')
            continue
        lines.append(f'{label}: {len(group)}, median minimum ESS {np.median(group[:, 1]):.1f}')
        for name, (energy, final) in zip(('Straight', 'Pooled', 'Branches', 'Halfway', 'MPPI'),
                                          group[:, 2:].mean(axis=0).reshape(5, 2)):
            lines.append(f'{name}: energy {energy:.2f} m, center endpoint error {final:.2f} m')
    return lines


def main():
    fit = [day_data(d) for d in range(1, 6)]
    train = np.vstack(fit[:2])
    scale = calibration(train, np.vstack(fit[2:]))
    history = library(fit)
    controls = path_controls()
    report = [f'95% scale slow {scale[0]:.4f}, moving {scale[1]:.4f}']
    results, forecasts = [], []
    example = None
    for day in (6, 7, 8):
        test = day_data(day)
        motion = moving(test)
        radius = test[:, 6] * scale[motion.astype(int)]
        error = corrected(train, test) * test[:, 6]
        base = np.linalg.norm(test[:, 7:9], axis=1) * test[:, 6]
        forecasts.append(np.column_stack((motion, radius, error, base)))
        available, rows, sample = five_minutes(history, test, controls)
        results.append(rows)
        if example is None:
            example = sample
        report.extend([f'January {day}: {len(error)} forecasts, coverage {(error <= radius).mean():.2%}, '
                       f'{available} five-minute windows', *summary(rows)])
    motion, radius, error, base = np.vstack(forecasts).T
    report.append('January 6–8')
    for name, use in [('All', motion >= 0), ('Moving', motion == 1), ('Slow', motion == 0)]:
        report.append(f'{name}: {use.sum()} reports, mean Kalman {base[use].mean():.2f} m, '
                      f'corrected {error[use].mean():.2f} m, coverage {(error[use] <= radius[use]).mean():.2%}, '
                      f'mean radius {radius[use].mean():.2f} m')
    report.extend(summary(np.vstack(results)))
    for seed in (43, 44):
        controls = path_controls(seed)
        rows = np.vstack([five_minutes(history, day_data(d), controls)[1] for d in (6, 7, 8)])
        report.append(f'Seed {seed}: MPPI energy {rows[:, -2].mean():.2f} m, '
                      f'multiple branches {rows[rows[:, 0] > 1, -2].mean():.2f} m')
    print(*report, sep='\n')
    Path('docs/paths.txt').write_text('\n'.join(report) + '\n')
    if example is not None:
        np.savez('output/branches.npz', *example)


if __name__ == '__main__':
    main()
