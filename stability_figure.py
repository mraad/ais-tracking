"""Separate the effect of score history from the choice of a fixed threshold."""
import csv
from statistics import mean

import matplotlib.pyplot as plt

from stability import AGES

with open('docs/stability.csv') as src:
    rows = list(csv.DictReader(src))

fig, axes = plt.subplots(1, 2, figsize=(7.6, 4.1), sharey=True, layout='constrained')
for ax, title, groups in zip(axes, ('Original thresholds', 'Full detector history'), (
        [('full', 'original', 'Full history'), ('short', 'original', 'Short score history'),
         ('restart', 'original', 'Restart both')],
        [('full', 'original', 'Original'), ('full', 'mixed', 'Mixed ages'),
         ('full', 'late', '90 prior reports')])):
    ax.axhspan(.09, .11, color='#daebd6')
    ax.axhline(.10, color='#58715a', ls=':', lw=1)
    for (mode, fit, label), color, marker in zip(groups, ('#b43e22', '#235caa', '#027368'), 'os^'):
        group = [r for r in rows if r['mode'] == mode and r['fit'].startswith(fit)]
        points = [mean(float(r['rate']) for r in group if int(r['age']) == age) for age in AGES]
        ax.plot(AGES, points, marker=marker, label=label, color=color)
    ax.set(xticks=AGES, title=title)
    ax.grid(axis='y', alpha=.22)
    ax.legend(loc='upper left', frameon=False, fontsize=8)
axes[0].set_ylabel('New quiet alerts per vessel-hour')
fig.supxlabel('Reports received before the one-minute test', fontsize=11)
fig.savefig('docs/stability.png', dpi=180)
