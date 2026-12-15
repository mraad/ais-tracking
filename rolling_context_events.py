"""Paired rolling target interventions at verified quiet thresholds."""
import csv
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from correlation_trial import PANEL
from motion_trial import scene
from rolling_context import (BATCH, MINUTES, RULES, START, WINDOW, onsets, scores,
                             vessel_errors, write)
from rolling_events import AGES, interval, metrics


def eligible(rows):
    cuts = {}
    for i, (method, rho) in enumerate(RULES):
        group = [r for r in rows if r['method'] == method and
                 (not r['rho'] if rho is None else float(r['rho']) == rho)]
        if sorted(int(r['age']) for r in group) != list(MINUTES):
            raise ValueError(f'Incomplete quiet verification for {method} at {rho}')
        cut, = {float(r['threshold']) for r in group}
        if all(r['passed'] == '1' and .09 <= float(r['rate']) <= .11 for r in group):
            cuts[i] = cut
    return cuts if 0 in cuts else {}


def changes(case):
    name = 'shared_bias' if case == 'fault' else 'turn'
    _, xy = scene(np.zeros((1, START+WINDOW, 2)), name)
    for t in range(WINDOW+1):
        shift = vessel_errors(xy[:, t:t+START, 1, None])[0]
        yield (0. if case == 'peers_only' else shift,
               0. if case == 'isolated' else shift)


def trial(noise, case):
    return np.stack([scores(noise[:, t:t+START], target, peer)
                     for t, (target, peer) in enumerate(changes(case))], axis=-1)


def evaluate(age, cuts):
    rng = np.random.default_rng(15002)
    noise = rng.normal(0, 5, (2, AGES[-1]+WINDOW, PANEL))[:, age-START:age+WINDOW]
    bootstrap = np.random.default_rng([15003, age])
    rows = []
    for case in ('isolated', 'coordinated', 'peers_only', 'fault'):
        x = np.concatenate([trial(noise[:, :, i:i+BATCH], case)
                            for i in range(0, PANEL, BATCH)], axis=1)
        up = {i: onsets(x[i], cut) for i, cut in cuts.items()}
        if case == 'coordinated':
            coordinated = {i: u.any(axis=1).astype(int) for i, u in up.items()}
        for i in cuts:
            if not i:
                continue
            method, rho = RULES[i]
            stats = metrics(np.stack((up[i], up[0])), bootstrap)
            separation = ['']*3
            if case in ('peers_only', 'fault'):
                stats[3:5] = stats[8:10] = ['', '']
            if case == 'peers_only':
                separation = interval(coordinated[i]-up[i].any(axis=1), bootstrap, fits=1)
            rows.append([age, rho, method, case, PANEL, *stats, *separation])
    return rows


if __name__ == '__main__':
    with open('docs/rolling-context.csv') as src:
        cuts = eligible(list(csv.DictReader(src)))
    rows = []
    if len(cuts) > 1:
        with ProcessPoolExecutor(max_workers=len(AGES)) as pool:
            for group in pool.map(evaluate, AGES, [cuts]*len(AGES)):
                rows.extend(group)
    fields = ' '.join(f'{m}_{s}' for m in ('context', 'C')
                      for s in ('alerts', 'no_alert', 'pct', 'mean_s', 'median_hit_s'))
    write('rolling-context-events',
          f'age rho method case episodes {fields} added removed difference_pp lo hi separation sep_lo sep_hi', rows)
