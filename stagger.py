"""Target onset and matched unchanged-target controls under staggered peer changes."""
import csv
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from development import WINDOW, errors, onsets
from motion_trial import scene
from target_check import METHODS, interval
from target_trial import DESIGN, FITS, LEVELS, PANEL, batches, detectors

SPLIT = 9101
BEFORE = 3


def schedules(n):
    yield 'none', ()
    for k in range(1, n+1):
        for name, offset in [('early', -2), ('same', 0), ('late', 2)]:
            yield name, (offset,)*k
    wave = tuple(i//2+1 for i in range(n))
    yield 'arriving', tuple(-i for i in reversed(wave))
    yield 'departing', wave


def scheduled_errors(domain, noise, offsets, target):
    """Offsets are first affected observations relative to the target clock."""
    streams, steps, _ = noise.shape
    if len(offsets) >= streams or any(i < -BEFORE or i >= WINDOW for i in offsets):
        raise ValueError('Invalid peer schedule')
    data = noise.copy()
    if domain == 'vessel':
        # Reuse the north displacement per report. Input noise is in units of 5 m.
        _, xy = scene(np.zeros((streams, steps, 2)), 'turn')
        step = xy[0, -WINDOW, 1]/5
    for j, offset in enumerate((0, *offsets)):
        if j == 0 and not target:
            continue
        length = WINDOW-offset
        change = step*np.arange(1, length+1)[:, None] if domain == 'vessel' else 1.5
        data[j, -length:] += change
    return errors(domain, data, 'quiet')


def outcomes(values, cuts):
    """Keep pre-target and post-target crossings separate, including missed windows."""
    result = np.zeros((3, len(METHODS), values.shape[1]), dtype=int)
    for fit in cuts:
        for j, t in enumerate(fit):
            up = onsets(values[j], t)
            post = up[:, BEFORE:]
            result[0, j] += up[:, :BEFORE].any(axis=1)
            result[1, j] += post.any(axis=1)
            result[2, j] += np.where(post.any(axis=1), post.argmax(axis=1), WINDOW)
    return result


def evaluate(domain, rho, ledger, fitted):
    scale = float(ledger[0]['scale'])
    cuts = []
    for i in range(FITS):
        c, _, f = ledger[3*i:3*i+3]
        g = fitted[i]
        assert c['fit'] == f['fit'] == g['fit'] == str(i+1)
        assert (c['method'], f['method']) == ('C', 'F')
        cuts.append([float(c['threshold']), float(f['threshold']), float(g['cut'])])
    rng = np.random.default_rng([SPLIT, list(DESIGN).index(domain), LEVELS.index(rho)])
    noise = list(batches(domain, SPLIT, PANEL, rho))
    level_rng = np.random.default_rng([SPLIT, list(DESIGN).index(domain), LEVELS.index(rho), 1])
    rows = []
    for name, offsets in schedules(len(noise[0])-1):
        pair = []
        for target in (True, False):
            runs = [detectors(scheduled_errors(domain, batch, offsets, target), scale,
                              BEFORE+WINDOW+1) for batch in noise]
            pair.append(outcomes(np.concatenate(runs, axis=1), cuts))
        (pre, positive, delay), (control_pre, negative, _) = pair
        np.testing.assert_array_equal(pre, control_pre)
        separation = positive-negative
        units = 10 if domain == 'vessel' else 1
        for j, method in enumerate(METHODS):
            rows.append([domain, rho, name, len(offsets), method, PANEL,
                         pre[j].mean()*100/FITS, positive[j].mean()*100/FITS,
                         negative[j].mean()*100/FITS, delay[j].mean()*units/FITS,
                         *interval(separation[j], level_rng),
                         *interval(separation[j]-separation[0], rng),
                         *interval(separation[j]-separation[1], rng)])
        print(domain, rho, name, len(offsets), flush=True)
    return rows


if __name__ == '__main__':
    with open('docs/matched-trial.csv') as source:
        ledger = list(csv.DictReader(source))
    with open('docs/target-trial.csv') as source:
        fitted = [r for r in csv.DictReader(source) if r['case'] == 'isolated']
    with ProcessPoolExecutor(max_workers=7) as pool:
        jobs = []
        for domain in DESIGN:
            for rho in LEVELS:
                groups = [[r for r in data if r['domain'] == domain and float(r['rho']) == rho]
                          for data in (ledger, fitted)]
                jobs.append(pool.submit(evaluate, domain, rho, *groups))
        rows = [row for job in jobs for row in job.result()]
    with open('docs/stagger.csv', 'w', newline='') as out:
        writer = csv.writer(out, lineterminator='\n')
        writer.writerow('domain rho timing peers method episodes pre_pct hit_pct false_pct delay separation lo hi vs_C lo_C hi_C vs_F lo_F hi_F'.split())
        writer.writerows(rows)
