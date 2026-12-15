"""Development-only design calculations for two domains. No detector outcomes."""
import csv
from math import ceil, sqrt
from pathlib import Path
from statistics import NormalDist

import numpy as np

NORMAL = NormalDist()
CRITICAL = NORMAL.inv_cdf(1 - .05/3)
TARGET = .98  # Six decision gates and four quiet-rate gates share 20% failure risk.
EPISODES = 64000
QUIET_COUNT = 4000
DRAWS = 100000


def required(discordance, difference, distance, calibration_sd):
    """Paired normal approximation. All inputs use probability units."""
    if not (abs(difference) <= discordance <= 1 and distance > 0 and calibration_sd >= 0):
        raise ValueError('Invalid decision probabilities or planning assumptions')
    available = (distance / (CRITICAL + NORMAL.inv_cdf(TARGET)))**2 - calibration_sd**2
    if available <= 0:
        return None
    return ceil((discordance - difference**2) / available)


def paired_power(rng, n, discordance, difference, distance, calibration_sd):
    """Simulate paired decision counts with an independent calibration perturbation."""
    added, removed, _ = rng.multinomial(
        n, [(discordance+difference)/2, (discordance-difference)/2, 1-discordance],
        size=DRAWS).T
    estimate = (added-removed)/n
    se = np.sqrt(((added+removed)/n - estimate**2)/(n-1) + calibration_sd**2)
    margin = estimate - difference + distance + rng.normal(0, calibration_sd, DRAWS)
    return np.mean(margin > CRITICAL*se)


def quiet_power(rng, expected, dispersion):
    """Independent calibration and verification count errors, with variance inflation."""
    calibration, verification = rng.poisson(expected/dispersion, (2, DRAWS))
    return np.mean((calibration > 0) & (10 * np.abs(verification-calibration) <= calibration))


def report():
    rng = np.random.default_rng(20261214)
    with Path('docs/study-power.csv').open('w', newline='') as out:
        writer = csv.writer(out, lineterminator='\n')
        writer.writerow('discordance difference distance calibration_sd required_n power_5000 power_32000 power_64000'.split())
        for q in (.05, .1, .2, .35, .5, .75, 1.):
            for difference, distance in ((.01,.01), (.02,.02), (.03,.03), (0.,.02), (-.01,.01)):
                for sd in (0., .0025, .005):
                    n = required(q, difference, distance, sd)
                    power = [paired_power(rng, size, q, difference, distance, sd)
                             for size in (5000, 32000, EPISODES)]
                    writer.writerow([q, difference, distance, sd, n if n is not None else 'unattainable',
                                     *power])
    with Path('docs/quiet-power.csv').open('w', newline='') as out:
        writer = csv.writer(out, lineterminator='\n')
        writer.writerow('expected vessel_hours county_months variance_ratio pass_probability'.split())
        for count in (100, 1000, 2000, QUIET_COUNT):
            for ratio in (1, 2):
                writer.writerow([count, count*10, count*100, ratio, quiet_power(rng, count, ratio)])


if __name__ == '__main__':
    report()
