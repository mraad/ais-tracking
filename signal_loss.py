"""Analytical benchmark for peer subtraction. No tracker fitting or test data."""
import csv
from math import erfc, sqrt
from pathlib import Path
from statistics import NormalDist

import numpy as np


def boundary(peers, fraction):
    """Pairwise quiet correlation at equal standardized shifts for full subtraction."""
    if peers < 1 or not np.all((0 <= fraction) & (fraction <= 1)):
        raise ValueError('Require peers and an affected weight between zero and one')
    return 1 - (1 - fraction)**2 / (1 + 1/peers)


def gain(peers, fraction, rho, weight=1.):
    """Relative standardized shift for equicorrelated unit-variance errors."""
    if (peers < 1 or not -1/peers <= rho < 1 or not 0 <= weight <= 1
            or not np.all((0 <= fraction) & (fraction <= 1))):
        raise ValueError('Invalid peer count, affected weight, correlation or subtraction weight')
    variance = rho*(1 - weight)**2 + (1 - rho)*(1 + weight**2/peers)
    return (1 - weight*fraction) / sqrt(variance)


def power(shift, alpha=.05):
    """Two-sided Gaussian rejection probability at one prespecified observation."""
    if not 0 < alpha < 1:
        raise ValueError('Require a false-alert probability between zero and one')
    cutoff = -NormalDist().inv_cdf(alpha/2)
    return (erfc((cutoff - shift)/sqrt(2)) + erfc((cutoff + shift)/sqrt(2)))/2


if __name__ == '__main__':
    with Path('docs/signal-loss.csv').open('w', newline='') as out:
        writer = csv.writer(out, lineterminator='\n')
        writer.writerow('peers affected rho_equal rho gain shift individual_power relative_power'.split())
        for peers in (2, 4, 6, 8, 16):
            for affected in range(peers+1):
                p = affected/peers
                for rho in (0, .25, .5, .75, .9):
                    ratio = gain(peers, p, rho)
                    for shift in (.5, 1, 1.5, 2, 3):
                        writer.writerow([peers, affected, round(boundary(peers, p), 6), rho,
                                         round(ratio, 6), shift, round(power(shift), 6),
                                         round(power(shift*ratio), 6)])
