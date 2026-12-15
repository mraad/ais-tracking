"""Matched common-level and target-residual charts on the development histories."""
import csv
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from correlation_trial import DESIGN, EVENTS, FITS, LEVELS, PANEL, WINDOWS, batches, scores
from development import calibrate, errors, onsets

CASES = (*EVENTS, 'peers_only')


def components(z):
    level = z.mean(axis=0)
    return np.stack((level, z[0]-level))


def scales(domain, rho):
    training = [components(errors(domain, noise, 'quiet'))
                for noise in batches(domain, 0, PANEL, rho)]
    return np.concatenate(training, axis=2).std(axis=(1, 2))


def chart(z, sd):
    """Broadcast a common alarm to every target. Use a single combined state."""
    return np.max(abs(components(z[:, -7:])) / sd[:, None, None], axis=0).T


def quiet(domain, rho, split, sd):
    return np.concatenate([chart(errors(domain, noise, 'quiet'), sd)
                           for noise in batches(domain, split, WINDOWS[domain], rho)])


def fit_chart(domain, rho, split, sd):
    x = quiet(domain, rho, split, sd)
    cut = calibrate(x, 4000)
    assert onsets(x, cut).sum() == 4000
    print(domain, rho, split, flush=True)
    return cut


def hit(x, threshold):
    return onsets(x, threshold).any(axis=1)


def losses(c, f, tc, tf):
    """Partition C-only episodes by restoring one setting at a time."""
    lost = hit(c, tc) & ~hit(f, tf)
    lower = hit(f, tc)[lost]
    separate = hit(c, tf)[lost]
    return np.bincount(lower.astype(int) + 2*separate, minlength=4)


def case_errors(domain, noise, case):
    if case != 'peers_only':
        return errors(domain, noise, case)
    z = errors(domain, noise, 'coordinated')
    z[0] = errors(domain, noise, 'quiet')[0]
    return z


def panel(domain, rho, scale, sd, case):
    values = []
    for noise in batches(domain, 101, PANEL, rho):
        z = case_errors(domain, noise, case)
        c, e, f = scores(z, scale)
        values.append((c, f, chart(z, sd), e))
    return [np.concatenate(x) for x in zip(*values)]


def evaluate(domain, rho, sd, thresholds, ledger):
    verification = quiet(domain, rho, 100, sd)
    exposure = WINDOWS[domain]*DESIGN[domain][1]
    rates = [onsets(verification, t).sum()/exposure for t in thresholds]
    rows = []
    for case in CASES:
        c, f, g, e = panel(domain, rho, float(ledger[0]['scale']), sd, case)
        for i, tg in enumerate(thresholds):
            ref, peer, joint = ledger[3*i:3*i+3]
            assert (ref['method'], peer['method'], joint['method']) == ('C', 'E', 'F')
            assert ref['fit'] == peer['fit'] == joint['fit'] == str(i+1)
            tc, tf = float(ref['threshold']), float(joint['threshold'])
            assert tf > tc
            a, b, h = hit(c, tc), hit(f, tf), hit(g, tg)
            relative = hit(e, float(peer['threshold']))
            parts = losses(c, f, tc, tf)
            if case in EVENTS:
                assert relative.sum() == int(peer[case])
                assert a.sum() == int(ref[case]) and b.sum() == int(joint[case])
                assert parts.sum() == int(joint[case+'_removed'])
                assert (b & ~a).sum() == int(joint[case+'_added'])
            rows.append([domain, rho, i+1, case, *sd, tg, exposure, rates[i], PANEL,
                         a.sum(), b.sum(), h.sum(), (h & ~a).sum(), (a & ~h).sum(),
                         (h & ~b).sum(), (b & ~h).sum(), (b & ~a).sum(), *parts, relative.sum()])
    return rows


if __name__ == '__main__':
    with open('docs/matched-trial.csv') as source:
        ledger = list(csv.DictReader(source))
    with ProcessPoolExecutor(max_workers=7) as pool:
        jobs = []
        for domain in DESIGN:
            for rho in LEVELS:
                sd = scales(domain, rho)
                group = [r for r in ledger if r['domain'] == domain and float(r['rho']) == rho]
                fits = [pool.submit(fit_chart, domain, rho, split, sd) for split in range(1, FITS+1)]
                jobs.append((domain, rho, sd, group, fits))
        results = [pool.submit(evaluate, d, r, s, [t.result() for t in fits], group)
                   for d, r, s, group, fits in jobs]
        rows = [row for job in results for row in job.result()]
    with Path('docs/chart-trial.csv').open('w', newline='') as out:
        writer = csv.writer(out, lineterminator='\n')
        writer.writerow('domain rho fit case level_sd residual_sd chart_cut exposure chart_rate episodes C F chart chart_added_C chart_removed_C chart_added_F chart_removed_F F_added_C neither lower_only separate_only either E'.split())
        writer.writerows(rows)
