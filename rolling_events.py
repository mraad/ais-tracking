"""Compare paired turn and fault decisions only after quiet verification."""
import csv

import numpy as np

from correlation_trial import PANEL
from motion_trial import scene
from rolling import (AGES, START, WINDOW, onsets, paths, rolling_scores, vessel_errors,
                     window, write)
from target_check import interval


def eligible(rows):
    verified = {(int(r['age']), r['method']): float(r['threshold']) for r in rows
                if r['passed'] == '1' and .09 <= float(r['rate']) <= .11}
    for age in AGES:
        if (age, 'rolling') in verified and (age, 'full') in verified:
            yield age, verified[age, 'rolling'], verified[age, 'full']


def compare(y, age, rolling_cut, full_cut):
    rolling = rolling_scores(y[:, age-START:age+WINDOW])
    full = window(paths(vessel_errors(y[:, :age+WINDOW])[0]), age)
    return np.stack([onsets(rolling, rolling_cut), onsets(full, full_cut)])


def metrics(up, rng):
    hits = up.any(axis=2)
    delta = hits[0].astype(int)-hits[1]
    delay = np.where(up, np.arange(WINDOW)*10, 60).min(axis=2)
    values = []
    for h, d in zip(hits, delay):
        values.extend([h.sum(), (~h).sum(), 100*h.mean(), d.mean(),
                       np.median(d[h]) if h.any() else ''])
    return [*values, (delta > 0).sum(), (delta < 0).sum(), *interval(delta, rng, fits=1)]


def events(rows):
    rng = np.random.default_rng(14002)
    noise = rng.normal(0, 5, (1, AGES[-1]+WINDOW, PANEL))
    for age, rolling_cut, full_cut in eligible(rows):
        for case in ('turn', 'shared_bias'):
            _, xy = scene(np.zeros((1, START+WINDOW, 2)), case)
            batches = []
            for i in range(0, PANEL, 500):
                y = noise[:, :age+WINDOW, i:i+500].copy()
                y[:, age:] += xy[:, START:, 1, None]
                batches.append(compare(y, age, rolling_cut, full_cut))
            up = np.concatenate(batches, axis=1)
            yield [age, case, PANEL, *metrics(up, rng)]


if __name__ == '__main__':
    with open('docs/rolling.csv') as src:
        rows = list(csv.DictReader(src))
    fields = ' '.join(f'{m}_{s}' for m in ('rolling', 'full')
                      for s in ('hits', 'misses', 'pct', 'mean_s', 'median_hit_s'))
    write('rolling-events', f'age case episodes {fields} added removed difference_pp lo hi', events(rows))
