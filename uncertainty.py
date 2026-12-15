"""Resample development histories and check calibration on fresh county splits."""
import csv
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from correlation_trial import (DESIGN, EVENTS, LEVELS, PANEL, WINDOWS, batches,
                               errors, fit, scores, training_scale)
from development import onsets

CACHE = Path('output/recheck/uncertainty')
DRAWS = 10000
EXTRA = 60


def histories(domain, rho, scale, split, case, n):
    values = np.empty((2, n, 7))
    start = 0
    for noise in batches(domain, split, n, rho):
        end = start + noise.shape[-1]
        c, _, f = scores(errors(domain, noise, case), scale)
        values[:, start:end] = c, f
        start = end
    return values


def prepare(domain, rho):
    scale = training_scale(domain, rho)
    prefix = CACHE / f'{domain}-{rho}'
    quiet = histories(domain, rho, scale, 1, 'quiet', WINDOWS[domain])
    np.save(f'{prefix}-quiet.npy', quiet)
    events = np.stack([histories(domain, rho, scale, 101, e, PANEL) for e in EVENTS])
    np.save(f'{prefix}-events.npy', events)
    print('prepared', domain, rho, flush=True)


def county_fit(args):
    rho, split, scale = args
    c, _, f = fit('county', split, scale, rho)
    return rho, split, c, f


def generate():
    CACHE.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(max_workers=6) as pool:
        jobs = [pool.submit(prepare, domain, rho) for domain in DESIGN for rho in LEVELS]
        scales = {rho: training_scale('county', rho) for rho in (.2, .8)}
        tasks = [(rho, split, scales[rho]) for rho in scales
                 for split in range(7, 7+EXTRA)]
        for job in jobs:
            job.result()
        with (CACHE/'fits.csv').open('w', newline='') as out:
            csv.writer(out).writerows(pool.map(county_fit, tasks))


def sweep(x):
    """Descending score order. Crossing counts change just below each score."""
    rising = (x[:, 1:] > x[:, :-1]).astype(np.int32)
    change = np.zeros_like(x, dtype=np.int32)
    change[:, :-1] -= rising
    change[:, 1:] += rising
    order = np.argsort(x.ravel())[::-1]
    values = x.ravel()[order]
    assert np.all(np.diff(values) < 0)
    return values, order//x.shape[1], change.ravel()[order]


def select(plan, weights, limit):
    values, ids, change = plan
    w = weights[ids]
    counts = np.cumsum(w*change, dtype=np.int32)
    counts[1:] = counts[:-1]
    counts[0] = 0
    counts[(counts > limit) | (w == 0)] = -1
    return values[counts.argmax()]


def refits(quiet, rng, draws=DRAWS, limit=4000, tail=18000):
    """Exactly group windows outside both threshold searches by their decile counts."""
    _, n, width = quiet.shape
    lower = np.quantile(quiet, .88, axis=(1, 2))
    floors = [np.partition(x.ravel(), -tail)[-tail] for x in quiet]
    keep = np.any(quiet.max(axis=2) >= np.array(floors)[:, None], axis=0)
    high = (quiet > lower[:, None, None]).sum(axis=2)
    labels = high[0, ~keep]*(width+1) + high[1, ~keep]
    groups, sizes = np.unique(labels, return_counts=True)
    freq = np.r_[np.ones(keep.sum()), sizes]/n
    above = np.column_stack((high[:, keep], np.array(divmod(groups, width+1))))
    plans = []
    for x, low, floor in zip(quiet, lower, floors):
        retained = x[keep]
        values, ids, change = sweep(retained)
        assert floor > low
        # Every such crossing counts at every threshold between low and floor.
        persistent = ((retained[:, :-1] <= low) & (retained[:, 1:] > floor)).sum(axis=1)
        plans.append(((values[:tail], ids[:tail], change[:tail]), persistent))
    out = np.empty((draws, 2))
    for i in range(draws):
        w = rng.multinomial(n, freq)
        assert np.all(above @ w > .1*n*width + 1)
        for j, (plan, persistent) in enumerate(plans):
            counts = w[:len(persistent)]
            assert counts @ persistent > limit
            assert counts[plan[1]].sum() < .1*n*width - 1
            out[i, j] = select(plan, counts, limit)
    return out


def differences(events, cuts):
    c, f = cuts
    return np.array([onsets(y, f).any(axis=1).astype(int)-onsets(x, c).any(axis=1)
                     for x, y in events])


def bootstrap(args):
    domain, rho = args
    prefix = CACHE / f'{domain}-{rho}'
    quiet = np.load(f'{prefix}-quiet.npy', mmap_mode='r')
    events = np.load(f'{prefix}-events.npy')
    rng = np.random.default_rng([61027, list(DESIGN).index(domain), LEVELS.index(rho)])
    cuts = refits(quiet, rng)
    print('refit', domain, rho, flush=True)
    result = np.empty((DRAWS, 3))
    for i, pair in enumerate(cuts):
        delta = differences(events, pair)
        result[i] = delta[:, rng.integers(PANEL, size=PANEL)].mean(axis=1)*100
    np.save(f'{prefix}-draws.npy', result)
    print('done', domain, rho, flush=True)


def resample():
    with ProcessPoolExecutor(max_workers=6) as pool:
        list(pool.map(bootstrap, [(d, r) for d in DESIGN for r in LEVELS]))


def boundary_check():
    """Known one-update nulls with paired scores U and 1-U, shifted for events."""
    rng = np.random.default_rng(61239)
    n, limit, trials, inner = 5000, 250, 3000, 2000
    boundaries = np.array([0., -.02, .02])
    rejected = np.zeros(3, dtype=int)
    covered = np.zeros(3, dtype=int)
    for _ in range(trials):
        quiet, event = np.sort(rng.random((2, n)), axis=1)
        # Order statistics of resampled uniform ranks, counting ties in the sample.
        a, _, b = rng.dirichlet([limit+1, n-2*limit-1, limit+1], inner).T
        low = quiet[(n*a).astype(int)]
        high = quiet[(n*(1-b)).astype(int)]
        p = np.searchsorted(event, low + boundaries[:, None])/n
        q = 1 - np.searchsorted(event, high)/n
        assert np.all(p+q <= 1)
        added = rng.binomial(n, p)
        removed = rng.binomial(n-added, q/(1-p))
        tail = .05/3
        lo, left, right, hi = np.quantile((added-removed)/n, [tail, .025, .975, 1-tail], axis=1)
        rejected += np.where(boundaries == .02, hi < boundaries, lo > boundaries)
        covered += (left <= boundaries) & (right >= boundaries)
    with Path('docs/boundary-check.csv').open('w', newline='') as out:
        writer = csv.writer(out, lineterminator='\n')
        writer.writerow(['event', 'boundary', 'trials', 'draws', 'rejected', 'covered'])
        writer.writerows(zip(EVENTS, boundaries, [trials]*3, [inner]*3, rejected, covered))


def report():
    with open('docs/matched-trial.csv') as source:
        ledger = list(csv.DictReader(source))
    with Path('docs/uncertainty.csv').open('w', newline='') as out:
        writer = csv.writer(out, lineterminator='\n')
        writer.writerow(['domain', 'rho', 'event', 'fit1_pp', 'lower95', 'upper95',
                         'lower_one_sided', 'upper_one_sided', 'bootstrap_sd', 'six_fit_mean'])
        for domain in DESIGN:
            for rho in LEVELS:
                prefix = CACHE / f'{domain}-{rho}'
                group = [r for r in ledger if r['domain'] == domain and float(r['rho']) == rho]
                events = np.load(f'{prefix}-events.npy')
                diffs = []
                for c, _, f in np.array(group).reshape(-1, 3):
                    delta = differences(events, [float(r['threshold']) for r in (c, f)])
                    for e, d in zip(EVENTS, delta):
                        assert (d > 0).sum() == int(f[e+'_added'])
                        assert (d < 0).sum() == int(f[e+'_removed'])
                    diffs.append(delta.mean(axis=1)*100)
                draws = np.load(f'{prefix}-draws.npy')
                assert draws.shape == (DRAWS, 3)
                for j, e in enumerate(EVENTS):
                    x = draws[:, j]
                    writer.writerow([domain, rho, e, diffs[0][j],
                                     *np.quantile(x, [.025, .975, .05/3, 1-.05/3]),
                                     x.std(ddof=1), np.mean(diffs, axis=0)[j]])
    with (CACHE/'fits.csv').open() as source, Path('docs/county-refits.csv').open('w', newline='') as out:
        writer = csv.writer(out, lineterminator='\n')
        writer.writerow(['rho', 'split', 'C', 'F', *EVENTS])
        for rho, split, c, f in csv.reader(source):
            events = np.load(CACHE/f'county-{rho}-events.npy', mmap_mode='r')
            delta = differences(events, [float(c), float(f)])
            writer.writerow([rho, split, c, f, *delta.mean(axis=1)*100])


if __name__ == '__main__':
    generate()
    resample()
    report()
    boundary_check()
