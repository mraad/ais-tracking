"""Exploratory spatial clustering of forecast misses by six-hour interval."""

import csv
from collections import defaultdict
from math import erfc, sqrt
from pathlib import Path

import numpy as np

from adaptive import magnitude
from forecast_data import R95, day_data, observed_positions


def local_scores(a):
    observed = observed_positions(a)
    return cluster_scores(np.floor(observed / 2000).astype(int), magnitude(a) > R95)


def cluster_scores(cells, misses, minimum=5):
    sites, group, n = np.unique(cells, axis=0, return_inverse=True, return_counts=True)
    keep = n >= minimum
    rate = np.bincount(group, weights=misses)[keep] / n[keep]
    sites = sites[keep]
    if len(rate) < 10 or not rate.std():
        return {}
    # Binary queen neighborhood, including the center cell (Gi*).
    near = np.max(np.abs(sites[:, None] - sites), axis=2) <= 1
    k = near.sum(axis=1)
    scale = rate.std() * np.sqrt(k * (len(rate) - k) / (len(rate) - 1))
    return {tuple(sites[i]): near[i] @ (rate - rate.mean()) / scale[i]
            for i in np.flatnonzero((k >= 2) & (scale > 0))}


def trend(values):
    """Tie-corrected Mann–Kendall normal approximation."""
    a = np.asarray(values)
    n = len(a)
    score = np.sign(np.triu(a[None, :] - a[:, None], 1)).sum()
    ties = np.unique(a, return_counts=True)[1]
    var = (n*(n-1)*(2*n+5) - np.sum(ties*(ties-1)*(2*ties+5))) / 18
    z = (score - np.sign(score)) / sqrt(var) if var > 0 else 0
    return z, erfc(abs(z) / sqrt(2))


def discoveries(tests):
    """Benjamini-Hochberg cutoff for a family of (statistic, p-value) pairs."""
    ranked = sorted(tests, key=lambda k: tests[k][1])
    cutoff = max((i for i, k in enumerate(ranked, 1) if tests[k][1] <= .05*i/len(tests)), default=0)
    return set(ranked[:cutoff])


def main():
    series = defaultdict(dict)
    for day in range(1, 6):
        data = day_data(day)
        for interval in range(4):
            window = data[data[:, 0] // 21600 == interval]
            for cell, score in local_scores(window).items():
                series[cell][(day-1)*4 + interval] = score
    tests = {k: trend(list(v.values())) for k, v in series.items() if len(v) >= 10}
    passed = discoveries(tests)
    with Path('docs/trends.csv').open('w', newline='') as out:
        writer = csv.writer(out)
        writer.writerow(['east_km', 'north_km', 'bins', 'trend_z', 'p', 'passed_fdr',
                         *[f'Jan{1+i//4}_{i%4*6:02}UTC' for i in range(20)]])
        for key, scores in sorted(series.items()):
            writer.writerow([2*key[0]+1, 2*key[1]+1, len(scores), *tests.get(key, ('', '')),
                             key in passed if key in tests else '',
                             *[scores.get(i, '') for i in range(20)]])
    print(f'{len(series)} cells scored, {len(tests)} tested, {len(passed)} pass 5% FDR')


if __name__ == '__main__':
    main()
