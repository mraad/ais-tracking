"""Development study of simultaneous noise correlation with fixed or matched thresholds."""
import csv
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from development import DESIGN, EVENTS, calibrate, errors, onsets, paths, sample

LEVELS = (0., .2, .5, .8)
WINDOWS = {'vessel': 2400000, 'county': 66667}
FITS = 6
PANEL = 16000
METHODS = 'CEF'


def batches(domain, split, n, rho):
    """Reuse the same independent and shared draws at every correlation."""
    rng = np.random.default_rng([41027, list(DESIGN).index(domain), split])
    for start in range(0, n, 500):
        noise = sample(domain, rng, min(500, n-start))
        common = rng.normal(size=noise[0].shape)
        yield np.sqrt(1-rho)*noise + np.sqrt(rho)*common


def relative(z):
    return z[0] - z[1:].mean(axis=0)


def training_scale(domain, rho):
    return np.std(np.concatenate([relative(errors(domain, noise, 'quiet')).ravel()
                                  for noise in batches(domain, 0, PANEL, rho)]))


def scores(z, scale, width=7):
    c = paths(z[0])[-width:].T
    e = paths(relative(z)/scale)[-width:].T
    return c, e, np.maximum(c, e)


def fit(domain, split, scale, rho=0.):
    n = WINDOWS[domain]
    x = np.empty((2, n, 7))
    start = 0
    for noise in batches(domain, split, n, rho):
        end = start + noise.shape[-1]
        x[:, start:end] = scores(errors(domain, noise, 'quiet'), scale)[:2]
        start = end
    cuts = []
    for values in (*x, np.maximum(*x)):
        t = calibrate(values, 4000)
        assert onsets(values, t).sum() == 4000
        cuts.append(t)
    print('fit', domain, rho, split, flush=True)
    return cuts


def evaluate(domain, rho, scale, thresholds):
    n = WINDOWS[domain]
    counts = np.zeros((FITS, len(METHODS)), dtype=int)
    for noise in batches(domain, 100, n, rho):
        x = scores(errors(domain, noise, 'quiet'), scale)
        for row, cuts in zip(counts, thresholds):
            row += [onsets(v, t).sum() for v, t in zip(x, cuts)]
    events = np.zeros((FITS, len(METHODS), len(EVENTS), 3), dtype=int)
    for noise in batches(domain, 101, PANEL, rho):
        for k, case in enumerate(EVENTS):
            x = scores(errors(domain, noise, case), scale)
            for row, cuts in zip(events, thresholds):
                hits = np.array([onsets(v, t).any(axis=1) for v, t in zip(x, cuts)])
                row[:, k, 0] += hits.sum(axis=1)
                row[:, k, 1] += (hits & ~hits[0]).sum(axis=1)
                row[:, k, 2] += (~hits & hits[0]).sum(axis=1)
    print('verified', domain, rho, scale, flush=True)
    return counts, events


def run(pool, writer, domain, matched=False):
    scales = {rho: training_scale(domain, rho) for rho in LEVELS}
    if matched:
        plans = [(rho, 'matched', scales[rho]) for rho in LEVELS]
    else:
        plans = [(rho, 'fixed', scales[0]) for rho in LEVELS]
        plans += [(rho, 'local', scales[rho]) for rho in LEVELS[1:]]
    fits = {rho: [pool.submit(fit, domain, i+1, scales[rho], rho) for i in range(FITS)]
            for rho in (LEVELS if matched else (0.,))}
    jobs = []
    for rho, mode, scale in plans:
        thresholds = [job.result() for job in fits[rho if matched else 0]]
        jobs.append((rho, mode, scale, thresholds, pool.submit(evaluate, domain, rho, scale, thresholds)))
    exposure = WINDOWS[domain]*DESIGN[domain][1]
    for rho, mode, scale, thresholds, job in jobs:
        counts, events = job.result()
        for i, cuts in enumerate(thresholds):
            for j, method in enumerate(METHODS):
                writer.writerow([domain, rho, mode, scale, i+1, method, cuts[j], exposure,
                                 counts[i,j], counts[i,j]/exposure, PANEL, *events[i,j].ravel()])


if __name__ == '__main__':
    if sys.argv[1:] not in ([], ['--matched']):
        raise SystemExit('Usage: python correlation_trial.py [--matched]')
    matched = bool(sys.argv[1:])
    path = Path('docs/matched-trial.csv' if matched else 'docs/correlation-trial.csv')
    with ProcessPoolExecutor(max_workers=7) as pool, path.open('w', newline='') as out:
        writer = csv.writer(out, lineterminator='\n')
        writer.writerow(['domain', 'rho', 'mode', 'scale', 'fit', 'method', 'threshold', 'exposure',
                         'onsets', 'rate', 'episodes', *[e+s for e in EVENTS for s in ('', '_added', '_removed')]])
        for domain in DESIGN:
            run(pool, writer, domain, matched)
            out.flush()
