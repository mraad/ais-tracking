"""Show pointwise paired intervals for the first matched calibration fit."""
import csv

import matplotlib.pyplot as plt
import numpy as np

from correlation_trial import DESIGN, EVENTS, LEVELS


if __name__ == '__main__':
    with open('docs/uncertainty.csv') as source:
        rows = list(csv.DictReader(source))
    fig, axes = plt.subplots(2, 3, figsize=(10, 5.5), layout='constrained', sharey=True,
                             sharex='col')
    for ax, title in zip(axes[0], ('Isolated changes', 'Coordinated changes', 'Fault alerts')):
        ax.set_title(title)
    for domain, row in zip(DESIGN, axes):
        row[0].set_ylabel(domain.title()+' correlation')
        for ax, event, margin in zip(row, EVENTS, (0, -2, 2)):
            group = [r for r in rows if r['domain'] == domain and r['event'] == event]
            assert [float(r['rho']) for r in group] == list(LEVELS)
            points, lo, hi = np.array([[float(r[k]) for k in ('fit1_pp', 'lower95', 'upper95')]
                                       for r in group]).T
            y = np.arange(len(LEVELS))
            ax.axvline(margin, ls='--', color='#a44222', lw=1.5)
            ax.errorbar(points, y, xerr=[points-lo, hi-points], fmt='o', capsize=5,
                        ms=4, color='#00675e')
            ax.set_yticks(y, LEVELS)
            ax.set_ylim(3.5, -.5)
            ax.spines[['right', 'top']].set_visible(False)
    fig.supxlabel('Combined minus individual alert probability (percentage points)')
    fig.savefig('docs/uncertainty.png', dpi=160)
