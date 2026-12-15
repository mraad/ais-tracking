"""Follow quiet onset rates for five minutes after reports resume."""
import csv
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from delivery import (FITS, LEVELS, METHODS, START, WINDOW, innovations, paths,
                      relative, schedule, support, vessel_fits)
from recovery import GAPS, QUIET

MINUTES = 5
STEPS = MINUTES*WINDOW
RETURN = START+3
SHARDS = 4


def followup(name):
    a = schedule(name)
    later = np.arange(WINDOW, STEPS+3)*10.
    return np.column_stack((a, np.tile(later, (5, 1))))


def scores(z, scale, reset=False):
    """Score C, F and G on complete pairs. Keep all available target fixes for C."""
    if reset:
        z = z[:, -STEPS:]
    paired = z[:, np.isfinite(z[:, :, 0]).all(axis=0)]
    target = z[0, np.isfinite(z[0, :, 0])]
    width = STEPS if reset else STEPS+1
    c = paths(target)[-width:]
    f = np.maximum(c, paths(relative(paired)/scale)[-width:])
    g = c.copy()
    n = min(width, paired.shape[1]-2)
    g[-n:] = np.where(support(paired, n).T, f[-n:], c[-n:])
    return np.stack((c, f, g))


def states(z, name, scale, cuts):
    """First column is the last decision before return, including C fallback."""
    prev = scores(z, scale)
    active = prev[None] > cuts[:, :, None, None]
    if name == 'peer_gap':
        active[:, :, 0] = active[:, :1, 0]
    yield 'retain', active
    if name != 'sync':
        fresh = scores(z, scale, True)
        restarted = fresh[None] > cuts[:, :, None, None]
        yield 'reset', np.concatenate((active[:, :, :1], restarted), axis=2)


def summarize(active):
    up = ~active[:, :, :-1] & active[:, :, 1:]
    by_minute = up.reshape(FITS, 3, MINUTES, WINDOW, -1).sum(axis=3)
    return np.stack((by_minute.sum(axis=-1), (by_minute**2).sum(axis=-1)), axis=-1)


def recovered(passed):
    """Index of first passing minute in a final run of at least two."""
    return next((i for i in range(len(passed)-1) if all(passed[i:])), None)


def simulate(rho, shard):
    scale, cuts = vessel_fits(rho)
    rng = np.random.default_rng([12000, shard])
    schedules = {name: followup(name) for name in ('sync', *GAPS)}
    totals = {}
    assert QUIET % (500*SHARDS) == 0
    for _ in range(QUIET//(500*SHARDS)):
        noise = rng.normal(size=(5, RETURN+STEPS, 500))*np.sqrt(1-rho)
        noise += rng.normal(size=noise.shape[1:])*np.sqrt(rho)
        for name, a in schedules.items():
            z = innovations(noise, 'quiet', a, deadline=30+60*MINUTES)
            for mode, active in states(z, name, scale, cuts):
                key = name, mode
                totals[key] = totals.get(key, 0)+summarize(active)
    print(rho, shard, flush=True)
    return totals


def report(rho, totals):
    for (name, mode), data in totals.items():
        for j, method in enumerate(METHODS):
            counts, squares = data[:, j].transpose(2, 0, 1)
            rate = counts*60/QUIET
            se = 60*np.sqrt((squares-counts**2/QUIET)/(QUIET*(QUIET-1)))
            passed = ((rate >= .09) & (rate <= .11)).all(axis=0)
            first = recovered(passed)
            for t in range(MINUTES):
                for i in range(FITS):
                    r, width = rate[i, t], 1.96*se[i, t]
                    yield [rho, name, mode, method, t+1, t*60, i+1, QUIET, counts[i, t],
                           r, r-width, r+width, int(passed[t]), '' if first is None else 60*first]


if __name__ == '__main__':
    with ProcessPoolExecutor(max_workers=8) as pool:
        jobs = {r: [pool.submit(simulate, r, s) for s in range(SHARDS)] for r in LEVELS}
        rows = []
        for rho, group in jobs.items():
            parts = [job.result() for job in group]
            rows.extend(report(rho, {k: sum(p[k] for p in parts) for k in parts[0]}))
    with open('docs/persistence.csv', 'w', newline='') as out:
        writer = csv.writer(out, lineterminator='\n')
        writer.writerow('rho schedule mode method minute seconds_since_return fit episodes onsets rate lo hi passed recovery_s'.split())
        writer.writerows(rows)
