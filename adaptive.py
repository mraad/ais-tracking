"""Fit forecast circles and route guidance on January 1–2 only."""

from pathlib import Path

import numpy as np

from field import peer_matches
from forecast_data import R95, day_data, quantile_loss


def moving(a):
    return np.linalg.norm(a[:, 4:6], axis=1) >= 1


def cells(a):
    return np.floor(a[:, 2:4] / 2000).astype(int)


def magnitude(a):
    return np.linalg.norm(a[:, 7:9], axis=1)


def cell_statistics(train, errors):
    sites, group, counts = np.unique(cells(train), axis=0, return_inverse=True, return_counts=True)
    return sites, group, counts, np.log(np.maximum(errors, .01)), counts >= 20


def spatial_scale(train, target, *, errors=None):
    stats = cell_statistics(train, magnitude(train) if errors is None else errors)
    return kriging_scale(stats, cells(target))


def kriging_scale(stats, target_cells):
    """Bootstrap empirical Bayes simple kriging of local log error scales."""
    sites, group, counts, values, supported = stats
    keep = np.flatnonzero(supported)
    if len(keep) < 3:
        return np.ones(len(target_cells))
    y = np.array([values[group == i].mean() for i in keep]) - values.mean()
    sites = sites[keep]
    dist = np.linalg.norm(sites[:, None] - sites, axis=2)
    # Limit the precision of repeated reports in the same cell.
    nugget = np.diag(values.var() / np.minimum(counts[keep], 50) + .04)
    models = [(sill, length) for sill in (.04, .16, .64) for length in (.5, 1.5, 4)]
    cov = np.array([s * np.exp(-dist / length) + nugget for s, length in models])
    # These covariance matrices are positive definite because of the nugget.
    diagonal = np.diagonal(np.linalg.cholesky(cov), axis1=1, axis2=2)
    logdet = 2*np.log(diagonal).sum(axis=1)
    precision = np.linalg.inv(cov)

    def likelihood(samples):
        return -.5 * (logdet + np.einsum('bi,mij,bj->bm', samples, precision, samples))

    score = likelihood(y[None])[0]
    rng = np.random.default_rng(17)
    simulations = rng.multivariate_normal(np.zeros(len(y)), cov[score.argmax()], size=200)
    refits = likelihood(simulations).argmax(axis=1)
    weights = np.bincount(refits, minlength=len(models)) * np.exp(score - score.max())
    if not weights.sum():
        weights[score.argmax()] = 1
    query, index = np.unique(target_cells, axis=0, return_inverse=True)
    d = np.linalg.norm(query[:, None] - sites, axis=2)
    estimates = [s * np.exp(-d / length) @ p @ y for (s, length), p in zip(models, precision)]
    return np.exp(np.average(estimates, axis=0, weights=weights))[index]


def circles(train, test):
    speed = np.empty(len(test))
    local = np.empty(len(test))
    for moving_group in (True, False):
        fit = train[moving(train) == moving_group]
        use = moving(test) == moving_group
        if not len(fit):
            raise ValueError('Need both speed classes for calibration')
        speed[use] = np.quantile(magnitude(fit), .95)
        fitted = spatial_scale(fit, fit)
        local[use] = spatial_scale(fit, test[use]) * np.quantile(magnitude(fit) / fitted, .95)
    sd = test[:, 6]
    return {'Kalman': R95 * sd, 'Speed': speed * sd, 'Spatial': local * sd}


def neighbors(origins, velocity, pos, v):
    """Use an axis-aligned screen before the exact 500 m and 1 m/s checks."""
    near = np.flatnonzero((np.abs(origins[:, 0]-pos[0]) <= 500) &
                          (np.abs(origins[:, 1]-pos[1]) <= 500))
    distance = np.sum((origins[near]-pos)**2, axis=1)
    valid = np.flatnonzero((distance <= 500**2) & (np.sum((velocity[near]-v)**2, axis=1) <= 1))
    return near[valid[distance[valid].argsort()]]


def route_offset(history, position, velocity):
    nearest = neighbors(history[:, 2:4], history[:, 4:6], position, velocity)[:5]
    if len(nearest):
        return history[nearest, 7:9].mean(axis=0), len(nearest)
    return np.zeros(2), 0


def guidance(train, test):
    """Use the mean signed innovation of up to five similar moving forecasts."""
    history = train[moving(train)]
    goal = np.zeros((len(test), 2))
    matched = np.zeros(len(test), bool)
    for i in np.flatnonzero(moving(test)):
        goal[i], count = route_offset(history, test[i, 2:4], test[i, 4:6])
        matched[i] = count > 0
    return goal, matched


def smooth_noise(steps, seed):
    """Use paired opposite perturbations to cancel sampling drift."""
    noise = np.random.default_rng(seed).normal(size=(256, steps, 2))
    for j in range(1, steps):
        noise[:, j] = .9 * noise[:, j-1] + np.sqrt(1 - .9**2) * noise[:, j]
    return np.concatenate((noise, -noise))


def weights(cost, temperature):
    if temperature <= 0 or not np.isfinite(temperature):
        raise ValueError('Temperature must be positive and finite')
    w = np.exp((cost.min(axis=-1, keepdims=True) - cost) / temperature)
    return w / w.sum(axis=-1, keepdims=True)


def rollout(goal, seed=42, temperature=1.0):
    """One MPPI update over six substeps in units of forecast SD."""
    noise = smooth_noise(6, seed)
    endpoints = np.cumsum(noise, axis=1).sum(axis=1) / 21
    correction = np.empty_like(goal, dtype=float)
    ess = np.empty(len(goal))
    for start in range(0, len(goal), 512):
        batch = slice(start, start + 512)
        cost = np.sum((goal[batch, None] - endpoints)**2, axis=2) / 2
        w = weights(cost, temperature)
        correction[batch] = w @ endpoints
        ess[batch] = 1 / (w**2).sum(axis=1)
    return correction, ess


def exact_gain(temperature=1.0):
    """Gaussian terminal correction for the same linear rollouts."""
    step = np.arange(6)
    a = (6 - step) / 21
    variance = a @ (.9 ** np.abs(step[:, None] - step)) @ a
    return variance / (variance + temperature)


def common_errors(day, goal, matched):
    """Retrospective peer comparison on the same reports as route guidance."""
    offsets = np.r_[0, np.flatnonzero(np.diff(day[:, 1])) + 1]
    tracks = [(a[0, 0], a[:, 0], a[:, 2:4], a[:, 4:6], a[:, 7:9])
              for a in np.split(day, offsets[1:])]
    rows = []
    for track, i, z, peer in peer_matches(tracks):
        j = offsets[track] + i
        if matched[j]:
            rows.append(np.linalg.norm([z, z-peer, z-goal[j]], axis=1) * day[j, 6])
    return rows


def benchmark(train, test, day, common=None):
    error = magnitude(test) * test[:, 6]
    motion = moving(test)
    lines = [f'January {day}: {len(test)} forecasts, {motion.sum()} moving']
    for label, radius in circles(train, test).items():
        hit = error <= radius
        loss = quantile_loss(radius - error)
        lines.append(f'{label}: coverage {hit.mean():.2%}, moving {hit[motion].mean():.2%}, '
                     f'slow {hit[~motion].mean():.2%}, mean radius {radius.mean():.2f} m, '
                     f'quantile loss {loss.mean():.3f} m')
    goal, use = guidance(train, test)
    if common is not None:
        common.extend(common_errors(test, goal, use))
    lines.append(f'{use.sum()} matched reports')
    if not use.any():
        return lines
    g = goal[use]
    sd = test[use, 6]
    observed = test[use, 7:9]
    errors = {'Two fixes': test[use, 9], 'Kalman': error[use]}
    for label, correction in [('Route', g), ('Half route', .5*g), ('Exact', exact_gain()*g)]:
        errors[label] = np.linalg.norm(observed - correction, axis=1) * sd
    for seed in (42, 43, 44):
        correction, ess = rollout(g, seed)
        errors[f'MPPI {seed}'] = np.linalg.norm(observed - correction, axis=1) * sd
        lines.append(f'Seed {seed}: median ESS {np.median(ess):.1f} of 512')
    if day == '3–5':
        for temp in (.01, .1, 1., 10.):
            exact = np.linalg.norm(observed - exact_gain(temp)*g, axis=1) * sd
            means, effective = [], []
            for seed in (42, 43, 44):
                correction, ess = rollout(g, seed, temp)
                means.append((np.linalg.norm(observed - correction, axis=1) * sd).mean())
                effective.append(np.median(ess))
            lines.append(f'T={temp:g}: exact {exact.mean():.3f} m, sampled mean range '
                         f'{min(means):.3f}–{max(means):.3f} m, median ESS {np.median(effective):.1f}')
        corrected = np.linalg.norm(test[:, 7:9] - goal, axis=1) * test[:, 6]
        lines.append(f'All reports with Kalman fallback: uncorrected {error.mean():.3f} m, '
                     f'corrected {corrected.mean():.3f} m')
    for name, values in errors.items():
        lines.append(f'{name}: median {np.median(values):.2f} m, mean {values.mean():.3f} m, '
                     f'RMSE {np.sqrt(np.mean(values**2)):.2f} m')
    return lines


if __name__ == '__main__':
    train = np.vstack([day_data(1), day_data(2)])
    days = [day_data(d) for d in (3, 4, 5)]
    report, common = [], []
    for day, test in enumerate(days, 3):
        report.extend(benchmark(train, test, day, common) + [''])
    report.extend(benchmark(train, np.vstack(days), '3–5'))
    if common:
        base, peer, route = np.mean(common, axis=0)
        report.append(f'{len(common)} common reports: Kalman {base:.2f} m, peer {peer:.2f} m, route {route:.2f} m')
    print(*report, sep='\n')
    Path('docs/adaptive.txt').write_text('\n'.join(report))
