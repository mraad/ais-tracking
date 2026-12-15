"""Development-only target attribution on matched vessel and county histories."""
import csv
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from chart_trial import CASES, case_errors, hit
from correlation_trial import DESIGN, FITS, LEVELS, PANEL, WINDOWS, batches, scores
from development import calibrate, errors, onsets


def support(z, width=7):
    """Require larger signed accumulation on the target over three updates."""
    x = z[0, -(width+2):]
    y = z[1:, -(width+2):].mean(axis=0)
    return (abs(x[2:] + x[1:-1] + x[:-2]) > abs(y[2:] + y[1:-1] + y[:-2])).T


def detectors(z, scale, width=7):
    c, _, f = scores(z, scale, width)
    return c, f, np.where(support(z, width), f, c)


def quiet(domain, rho, scale, split):
    return np.concatenate([detectors(errors(domain, noise, 'quiet'), scale)[2]
                           for noise in batches(domain, split, WINDOWS[domain], rho)])


def fit(domain, rho, scale, split):
    x = quiet(domain, rho, scale, split)
    cut = calibrate(x, 4000)
    assert onsets(x, cut).sum() == 4000
    print('calibrated', domain, rho, split, flush=True)
    return cut


def decisions(domain, rho, scale, split, cuts, previous, case):
    values = [detectors(case_errors(domain, noise, case), scale)
              for noise in batches(domain, split, PANEL, rho)]
    c, f, g = (np.concatenate(v) for v in zip(*values))
    for i, cut in enumerate(cuts):
        ref, _, joint = previous[3*i:3*i+3]
        assert ref['fit'] == joint['fit'] == str(i+1)
        assert (ref['method'], joint['method']) == ('C', 'F')
        yield hit(c, float(ref['threshold'])), hit(f, float(joint['threshold'])), hit(g, cut)


def evaluate(domain, rho, scale, cuts, previous):
    x = quiet(domain, rho, scale, 100)
    exposure = WINDOWS[domain]*DESIGN[domain][1]
    rates = [onsets(x, t).sum()/exposure for t in cuts]
    rows = []
    for case in CASES:
        for i, (a, b, h) in enumerate(decisions(domain, rho, scale, 101, cuts, previous, case)):
            cut = cuts[i]
            rows.append([domain, rho, i+1, case, cut, exposure, rates[i], PANEL,
                         a.sum(), b.sum(), h.sum(), (h & ~a).sum(), (a & ~h).sum(),
                         (h & ~b).sum(), (b & ~h).sum()])
    print('verified', domain, rho, flush=True)
    return rows


if __name__ == '__main__':
    with open('docs/matched-trial.csv') as source:
        ledger = list(csv.DictReader(source))
    with ProcessPoolExecutor(max_workers=7) as pool:
        jobs = []
        for domain in DESIGN:
            for rho in LEVELS:
                group = [r for r in ledger if r['domain'] == domain and float(r['rho']) == rho]
                scale = float(group[0]['scale'])
                fits = [pool.submit(fit, domain, rho, scale, i+1) for i in range(FITS)]
                jobs.append((domain, rho, scale, fits, group))
        results = [pool.submit(evaluate, d, r, s, [j.result() for j in fits], group)
                   for d, r, s, fits, group in jobs]
        rows = [row for job in results for row in job.result()]
    with open('docs/chart-trial.csv') as source:
        baseline = list(csv.DictReader(source))
    assert len(rows) == len(baseline) == len(DESIGN)*len(LEVELS)*FITS*len(CASES)
    for row, original in zip(rows, baseline):
        for i, key in enumerate(('domain', 'rho', 'fit', 'case', 'cut', 'exposure', 'rate',
                                 'episodes', 'C', 'F')):
            if key not in ('cut', 'rate'):
                assert str(row[i]) == original[key]
    with Path('docs/target-trial.csv').open('w', newline='') as out:
        writer = csv.writer(out, lineterminator='\n')
        writer.writerow('domain rho fit case cut exposure rate episodes C F G added_C removed_C added_F removed_F'.split())
        writer.writerows(rows)
