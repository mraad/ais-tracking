"""Continuous 30-report C versus the expanding history on uninterrupted vessels."""
import csv
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from stability import (AGES, QUIET, SHARDS, START, WINDOW, calibrate, histories,
                       margin, onsets, paths, vessel_errors, vessel_fits, window)

MINUTES = tuple(range(START, AGES[-1]+1, WINDOW))


def rolling_scores(y):
    """One score per received fix, starting with report 30. Input is north metres."""
    return np.stack([paths(vessel_errors(y[:, end-START:end])[0])[-1]
                     for end in range(START, y.shape[1]+1)], axis=1)


def training(shard):
    panels = []
    for y in histories(14000, shard):
        full = paths(vessel_errors(y)[0])
        rolling = rolling_scores(y[:, :START+WINDOW])
        panels.append(np.stack([rolling] + [window(full, age) for age in AGES]))
    print('training', shard, flush=True)
    return np.concatenate(panels, axis=1)


def fit(parts):
    cuts = []
    for i in range(len(AGES)+1):
        panel = np.concatenate([part[i] for part in parts])
        cut = calibrate(panel, 4000)
        assert onsets(panel, cut).sum() == 4000
        cuts.append(cut)
    return cuts


def policies(cuts):
    original = vessel_fits(0.)[1][:, 0]
    for i, age in enumerate(MINUTES):
        yield age, 'rolling', cuts[0]
        if age in AGES:
            yield age, 'full', cuts[1+AGES.index(age)]
            for j, cut in enumerate(original):
                yield age, f'rolling_original_{j+1}', cut
                yield age, f'full_original_{j+1}', cut


def verify(shard, rules):
    totals = np.zeros((len(rules), 2), dtype=np.int64)
    for y in histories(14001, shard):
        full = paths(vessel_errors(y)[0])
        rolling = rolling_scores(y)
        for i, (age, name, cut) in enumerate(rules):
            start = age-START
            x = (rolling[:, start:start+WINDOW+1] if name.startswith('rolling')
                 else window(full, age))
            count = onsets(x, cut).sum(axis=1)
            totals[i] += count.sum(), count @ count
    print('verification', shard, flush=True)
    return totals


def quiet_report(rules, totals):
    for (age, name, cut), (count, squares) in zip(rules, totals, strict=True):
        rate = count*60/QUIET
        w = margin(count, squares)
        yield [age, name, cut, QUIET, count, rate, rate-w, rate+w, int(.09 <= rate <= .11)]


def write(name, fields, rows):
    with open(f'docs/{name}.csv', 'w', newline='') as out:
        writer = csv.writer(out, lineterminator='\n')
        writer.writerow(fields.split())
        writer.writerows(rows)


if __name__ == '__main__':
    with ProcessPoolExecutor(max_workers=SHARDS) as pool:
        cuts = fit(list(pool.map(training, range(SHARDS))))
        print('thresholds', cuts, flush=True)
        rules = list(policies(cuts))
        totals = sum(pool.map(verify, range(SHARDS), [rules]*SHARDS))
    write('rolling', 'age method threshold episodes onsets rate lo hi passed',
          quiet_report(rules, totals))
