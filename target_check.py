"""Evaluate frozen rules on fresh development episodes, conditional on the six fits."""
import csv
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from target_trial import CASES, DESIGN, FITS, LEVELS, PANEL, decisions

SPLIT = 8101
METHODS = ('C', 'F', 'G')


def interval(delta, rng, fits=FITS):
    """Resample episode IDs after summing their paired contrasts over fits."""
    values, counts = np.unique(delta, return_counts=True)
    draws = rng.multinomial(len(delta), counts/len(delta), size=10000)
    factor = 100/(fits*len(delta))
    return [delta.sum()*factor, *np.quantile((draws @ values)*factor, [.025, .975])]


def check(domain, rho, ledger, fitted):
    scale = float(ledger[0]['scale'])
    cuts = [float(r['cut']) for r in fitted if r['case'] == 'isolated']
    assert len(cuts) == FITS
    rng = np.random.default_rng([SPLIT, list(DESIGN).index(domain), LEVELS.index(rho)])
    totals = {}
    for case in CASES:
        hits = np.array(list(decisions(domain, rho, scale, SPLIT, cuts, ledger, case)))
        assert hits.shape == (FITS, len(METHODS), PANEL)
        totals[case] = hits.sum(axis=0)
    totals['separation'] = totals['isolated'] - totals['peers_only']
    rows = []
    for case, values in totals.items():
        c, f, g = values
        rows.append([domain, rho, case, *values.mean(axis=1)*100/FITS,
                     *interval(g-f, rng), *interval(g-c, rng)])
    return rows


if __name__ == '__main__':
    with open('docs/matched-trial.csv') as source:
        ledger = list(csv.DictReader(source))
    with open('docs/target-trial.csv') as source:
        fitted = list(csv.DictReader(source))
    with ProcessPoolExecutor(max_workers=7) as pool:
        jobs = []
        for domain in DESIGN:
            for rho in LEVELS:
                groups = [[r for r in rows if r['domain'] == domain and float(r['rho']) == rho]
                          for rows in (ledger, fitted)]
                jobs.append(pool.submit(check, domain, rho, *groups))
        rows = [row for job in jobs for row in job.result()]
    with open('docs/target-check.csv', 'w', newline='') as out:
        writer = csv.writer(out, lineterminator='\n')
        writer.writerow('domain rho case C F G G_minus_F lo_F hi_F G_minus_C lo_C hi_C'.split())
        writer.writerows(rows)
