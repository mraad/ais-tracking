"""Reproduce paired decisions from the original trials. Run each domain separately."""
import argparse
import csv
import sys

import numpy as np


def paired_counts(reference, alternative):
    both = np.count_nonzero(reference & alternative)
    removed = np.count_nonzero(reference & ~alternative)
    added = np.count_nonzero(~reference & alternative)
    neither = len(reference) - both - removed - added
    return both, removed, added, neither


def comparison(cases, names, scores, limits, baseline):
    hits = (scores > limits).any(axis=2)
    for j, case in enumerate(cases):
        for k, label in enumerate(names):
            if k == baseline:
                continue
            counts = paired_counts(hits[:, j, baseline], hits[:, j, k])
            both, removed, added, neither = counts
            n = sum(counts)
            # Resample paired trials conditional on the original calibration thresholds.
            draws = np.random.default_rng(42).multinomial(n, np.array(counts)/n, size=10000)
            bounds = np.quantile(100*(draws[:, 2]-draws[:, 1])/n, [.025, .975])
            yield (case, names[baseline], label, n, *counts, round(100*(added-removed)/n, 3),
                   *bounds.round(3))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('domain', choices=['ais', 'county'])
    domain = parser.parse_args().domain
    if domain == 'ais':
        from motion_trial import CASES, METHODS, simulate
        calibration = simulate(501, 500, ('steady',))[:, 0]
        limits = np.quantile(calibration.max(axis=1), .95, axis=0)
        rows = comparison(CASES, METHODS, simulate(502, 500, CASES), limits, 2)
    else:
        # Run from the county snapshot via stdin so its own model.py is imported.
        from confirmation import thresholds
        from waves import CASES, simulate
        limits = thresholds(simulate(271, 1000, ('stopped',), confirm=True)[:, 0, 3:])
        scores = simulate(272, 2000, confirm=True)[:, :, 3:]
        rows = comparison(CASES, ('fixed', 'local', 'confirmed'), scores, limits, 0)
    writer = csv.writer(sys.stdout, lineterminator='\n')
    writer.writerow('case reference alternative n both removed added neither change_pp low_pp high_pp'.split())
    writer.writerows(rows)
