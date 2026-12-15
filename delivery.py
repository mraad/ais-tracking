"""Causal vessel decisions during delivery delays and missing fixes."""
import csv
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from correlation_trial import relative
from development import paths
from motion_trial import START, WINDOW, scene
from target_check import METHODS, interval
from target_trial import FITS, LEVELS, PANEL, batches, detectors, support
from tracking import Motion

QUIET = 240000
SCHEDULES = ('sync', 'target_delay', 'peer_delay', 'mixed_delay', 'alternating',
             'peer_gap', 'target_gap', 'blackout')
CASES = ('quiet', 'isolated', 'coordinated', 'peers_only', 'fault')
TIMES = (np.arange(START+WINDOW)-START)*10


def schedule(name):
    """Seconds from onset. Missing reports never arrive. Delivery preserves stream order."""
    arrivals = np.tile(TIMES.astype(float), (5, 1))
    if name == 'target_delay':
        arrivals[0, START:] += 15
    elif name == 'peer_delay':
        arrivals[1:, START:] += 5
    elif name == 'mixed_delay':
        arrivals[1:, START:] += np.array([0, 5, 10, 15])[:, None]
    elif name == 'alternating':
        arrivals[1::2, START::2] = np.inf
        arrivals[2::2, START+1::2] = np.inf
    elif name == 'peer_gap':
        arrivals[1:, START:START+3] = np.inf
    elif name == 'target_gap':
        arrivals[0, START:START+3] = np.inf
    elif name == 'blackout':
        arrivals[0, START:] = np.inf
    elif name != 'sync':
        raise ValueError('Unknown delivery schedule')
    return arrivals


def align(arrivals):
    """At target receipt, use only delivered peer fixes no newer than target time."""
    target = np.flatnonzero((arrivals[0] < 60) & (TIMES >= TIMES[2]))
    indices = np.array([[np.flatnonzero((a <= arrivals[0, t]) & (TIMES <= TIMES[t]))[-1]
                         for t in target] for a in arrivals[1:]])
    age = (TIMES[target]-TIMES[indices]).max(axis=0)
    return target, indices, age


def innovations(noise, case, arrivals, deadline=60):
    """Forecast on measurement time. Missing fixes never enter the filter."""
    if case not in CASES:
        raise ValueError('Unknown intervention')
    name = dict(zip(CASES, ('steady', 'turn', 'group_turn', 'group_turn', 'shared_bias')))[case]
    _, xy = scene(np.zeros((5, noise.shape[1], 2)), name)
    if case == 'peers_only':
        xy[0, :, 1] = 0
    y = xy[:, :, 1, None]+5*noise
    z = np.full_like(y, np.nan)
    for j, a in enumerate(arrivals):
        state = Motion(y[j, 0], y[j, 1], 10, 5, .002)
        last = 1
        for t in np.flatnonzero(a < deadline)[2:]:
            pred, sd = state.update(10*(t-last), y[j, t])
            z[j, t] = (y[j, t]-pred)/sd
            last = t
    return z


def decisions(z, alignment, age_limit, scale):
    target, peers, age = alignment
    valid = age <= age_limit
    x = z[0, target]
    n = len(target)-START+3  # Last warm-up decision plus available target receipts.
    combined = np.concatenate((x[None], z[np.arange(1, 5)[:, None], peers]))
    if valid.all():
        return np.array(detectors(combined, scale, n))
    # Skip unavailable pairs in the relative path. The individual path keeps updating.
    c = paths(x)[-n:].T
    out = np.stack((c, c, c))
    paired = combined[:, valid]
    use = valid[-n:]
    width = use.sum()
    relative_score = paths(relative(paired)/scale)[-width:].T
    out[1][:, use] = np.maximum(c[:, use], relative_score)
    out[2][:, use] = np.where(support(paired, width), out[1][:, use], c[:, use])
    return out


def counts(values, thresholds, fallback, times):
    """Preserve the preceding active state across gaps and changes of method."""
    n = values.shape[1]
    hits = np.zeros((3, n), dtype=int)
    delay = np.zeros_like(hits)
    totals = np.zeros((FITS, 3), dtype=int)
    for i, cuts in enumerate(thresholds):
        high = values > np.where(fallback, cuts[0], cuts[:, None])[:, None, :]
        up = ~high[:, :, :-1] & high[:, :, 1:]
        hits += up.any(axis=2)
        delay += np.minimum.reduce(np.where(up, times, 60), axis=2, initial=60)
        totals[i] = up.sum(axis=(1, 2))
    return hits, delay, totals


def study(rho, name, scale, thresholds):
    arrivals = schedule(name)
    alignment = align(arrivals)
    target, _, age = alignment
    times = arrivals[0, target[target >= START]].astype(int)
    age = age[-len(times)-1:]
    limits = [0, 10] if np.any(age == 10) else [0]
    rng = np.random.default_rng([10001, LEVELS.index(rho), SCHEDULES.index(name)])
    rows = []
    positive = {}
    for case in CASES:
        n = QUIET if case == 'quiet' else PANEL
        parts = {limit: [] for limit in limits}
        for noise in batches('vessel', 10000 if case == 'quiet' else 10001, n, rho):
            z = innovations(noise, case, arrivals)
            for limit in limits:
                values = decisions(z, alignment, limit, scale)
                parts[limit].append(counts(values, thresholds, age > limit, times))
        for limit, pieces in parts.items():
            hits, delay, totals = zip(*pieces)
            hits = np.concatenate(hits, axis=1)
            totals = np.sum(totals, axis=0)
            delay = np.sum(delay, axis=(0, 2))/(n*FITS)
            if case == 'coordinated':
                positive[limit] = hits
            for j, method in enumerate(METHODS):
                separation = (interval(positive[limit][j]-hits[j], rng)
                              if case == 'peers_only' else ['']*3)
                rows.append([rho, name, limit, method, case, n, len(times),
                             int((age[1:] > limit).sum()) if j else 0,
                             int(((age[1:] > 0) & (age[1:] <= limit)).sum()) if j else 0,
                             hits[j].mean()*100/FITS, delay[j], *separation, *totals[:, j]])
    print(rho, name, flush=True)
    return rows


def vessel_fits(rho):
    with open('docs/matched-trial.csv') as src:
        matched = list(csv.DictReader(src))
    with open('docs/target-trial.csv') as src:
        checked = list(csv.DictReader(src))
    c, f, g = [[r for r in data if r['domain']=='vessel' and float(r['rho'])==rho
                and r[key]==value] for data, key, value in
               ((matched, 'method', 'C'), (matched, 'method', 'F'), (checked, 'case', 'isolated'))]
    for fits in (c, f, g):
        assert [int(row["fit"]) for row in fits] == list(range(1, FITS+1))
    cuts = np.array([[a['threshold'], b['threshold'], h['cut']]
                     for a, b, h in zip(c, f, g, strict=True)], float)
    return float(c[0]["scale"]), cuts


if __name__ == '__main__':
    with ProcessPoolExecutor(max_workers=7) as pool:
        jobs = []
        for rho in LEVELS:
            scale, cuts = vessel_fits(rho)
            for name in SCHEDULES:
                jobs.append(pool.submit(study, rho, name, scale, cuts))
        rows = [row for job in jobs for row in job.result()]
    with open('docs/delivery.csv', 'w', newline='') as out:
        writer = csv.writer(out, lineterminator='\n')
        writer.writerow('rho schedule max_age method case episodes receipts fallback stale alert_pct delay_s separation lo hi'.split()
                        + [f'onsets_{i+1}' for i in range(FITS)])
        writer.writerows(rows)
