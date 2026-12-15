"""Display matched target alert probabilities after 90 prior reports."""
import csv

import matplotlib.pyplot as plt
import numpy as np

from rolling_context import LEVELS

with open('docs/rolling-context-events.csv') as src:
    rows = [r for r in csv.DictReader(src) if int(r['age']) == 90]

fig, axes = plt.subplots(2, 2, figsize=(7.5, 5), sharex=True, sharey=True, layout='constrained')
for ax, case, title in zip(axes.flat, ('isolated', 'coordinated', 'peers_only', 'fault'),
                           ('Target turns alone', 'All five turn', 'Only peers turn', 'Shared position fault')):
    data = [r for r in rows if r['case'] == case]
    baseline, = {float(r['C_pct']) for r in data}
    ax.axhline(baseline, color='#333333', ls='--', label='C  Individual')
    for method, color, marker, label in [('F', '#b34420', 's', 'F  Combined'),
                                         ('G', '#1d6498', 'o', 'G  Target check')]:
        rates = {float(r['rho']): float(r['context_pct']) for r in data if r['method'] == method}
        ax.plot(LEVELS, [rates.get(r, np.nan) for r in LEVELS], marker=marker,
                color=color, label=label, markersize=5)
    ax.set(title=title, xticks=LEVELS, yticks=[0, 20, 40, 60], ylim=(-3, 78))
    ax.grid(axis='y', alpha=.2)
axes[0, 1].legend(loc='upper left', frameon=False, fontsize=8)
fig.supxlabel('Simultaneous noise correlation', fontsize=11)
fig.supylabel('Episodes with a new target alert (%)', fontsize=11)
fig.savefig('docs/rolling-context.png', dpi=180)
