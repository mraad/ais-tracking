"""Check quiet onset rates before scoring events after a three-fix outage."""
import csv
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from delivery import (CASES, FITS, LEVELS, METHODS, PANEL, START, align, batches,
                      decisions, innovations, schedule, vessel_fits)

GAPS = ('peer_gap', 'target_gap')
QUIET = 2400000
WAITS = range(4)


def recovery_mask(alignment, wait):
    """Use C through the first wait exact matches after a gap."""
    target, _, age = alignment
    fallback = age > 0
    left = 0
    for i in range(1, len(target)):
        if age[i] or target[i] != target[i-1]+1:
            left = wait
        if not age[i] and left:
            fallback[i] = True
            left -= 1
    return fallback[target >= START-1]


def evaluate(rho, gap, case, eligible=None):
    scale, cuts = vessel_fits(rho)
    arrivals = schedule(gap)
    alignment = align(arrivals)
    times = arrivals[0, alignment[0][alignment[0] >= START]]
    masks = [recovery_mask(alignment, w) for w in WAITS]
    quiet = case == 'quiet'
    n = QUIET if quiet else PANEL
    keys = [(0, 0)] + [(j, w) for j in (1, 2) for w in WAITS]
    if eligible is not None:
        keys = [k for k in keys if k in eligible]
    totals = {k: np.zeros((FITS, 5), int) for k in keys}
    for noise in batches('vessel', 11000 if quiet else 11001, n, rho):
        z = innovations(noise, case, arrivals)
        scores = decisions(z, alignment, 0, scale)
        # Keep the paired path current during the wait. Switch only the decision.
        high = scores[None] > cuts[:, :, None, None]
        for j, w in keys:
            state = np.where(masks[w], high[:, 0], high[:, j])
            up = ~state[:, :, :-1] & state[:, :, 1:]
            count = up.sum(axis=2)
            out = totals[j, w]
            out[:, 0] += count.sum(axis=1)
            out[:, 1] += (count**2).sum(axis=1)
            out[:, 2] += up[:, :, -3].sum(axis=1)
            out[:, 3] += (count > 0).sum(axis=1)
            if not quiet:
                out[:, 4] += np.where(up, times, 60).min(axis=2).sum(axis=1).astype(int)
    rows = []
    passed = set()
    for (j, w), data in totals.items():
        rate = data[:, 0]*60/n
        if quiet and (j == 0 or (0, 0) in passed) and np.all((rate >= .09) & (rate <= .11)):
            passed.add((j, w))
        for i, (onsets, squares, first, hits, delay) in enumerate(data):
            se = 60*np.sqrt((squares-onsets**2/n)/(n*(n-1)))
            stats = [rate[i], rate[i]-1.96*se, rate[i]+1.96*se, int((j, w) in passed)]
            rows.append([rho, gap, METHODS[j], w if j else '', case, i+1, n, len(times),
                         3-w if j else 0, onsets, first, hits, hits*100/n,
                         delay/n if case in ('isolated', 'coordinated') else '',
                         *(stats if quiet else ['']*4)])
    print(rho, gap, case, sorted(passed), flush=True)
    return rows, passed


if __name__ == '__main__':
    with ProcessPoolExecutor(max_workers=8) as pool:
        jobs = {(r, g): pool.submit(evaluate, r, g, 'quiet') for r in LEVELS for g in GAPS}
        checks = {k: job.result() for k, job in jobs.items()}
        rows = [row for result, _ in checks.values() for row in result]
        events = [pool.submit(evaluate, r, g, case, passed)
                  for (r, g), (_, passed) in checks.items() if len(passed) > 1
                  for case in CASES[1:]]
        for job in events:
            rows.extend(job.result()[0])
    with open('docs/recovery.csv', 'w', newline='') as out:
        writer = csv.writer(out, lineterminator='\n')
        writer.writerow('rho gap method wait case fit episodes receipts peer_decisions onsets first_return_onsets hits alert_pct delay_s rate lo hi eligible'.split())
        writer.writerows(rows)
