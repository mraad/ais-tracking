"""Compare the quiet rate after a gap with the uninterrupted control."""
import csv

import matplotlib.pyplot as plt
import numpy as np

from persistence import FITS, GAPS, MINUTES

with open('docs/persistence.csv') as src:
    rows = [r for r in csv.DictReader(src) if float(r['rho']) == .8]

fig, axes = plt.subplots(1, 2, figsize=(7.5, 4.4), sharey=True, layout='constrained')
minutes = range(1, MINUTES+1)
for ax, gap, title in zip(axes, GAPS, ('Peer outage', 'Target outage')):
    ax.axhspan(.9, 1.1, color='#cce7c8')
    for name, mode, method, label, color, marker in [
            (gap, 'retain', 'G', 'G retained', '#ae3820', 'o'),
            (gap, 'reset', 'G', 'G reset', '#265aa4', '^'),
            (gap, 'retain', 'C', 'C retained', '#027d76', 's'),
            ('sync', 'retain', 'G', 'G uninterrupted', '#414146', 'x')]:
        group = [r for r in rows if (r['schedule'], r['mode'], r['method']) == (name, mode, method)]
        rates = np.array([[float(r['rate'])/.1 for r in group if int(r['minute']) == t]
                          for t in minutes])
        assert rates.shape == (MINUTES, FITS)
        ax.plot(minutes, rates.mean(axis=1), color=color, marker=marker, label=label,
                linestyle='--' if name == 'sync' else '-')
    ax.set(yscale='log', xticks=list(minutes), title=title)
    ax.grid(axis='y', alpha=.2)
axes[0].set_yticks([.7, 1, 2, 5, 10, 20, 40], ["0.7", "1", "2", "5", "10", "20", "40"])
axes[0].set_ylabel('Quiet alert rate / budget')
axes[0].legend(frameon=False, fontsize=8)
fig.supxlabel('Minute after reports resume', fontsize=11)
fig.savefig('docs/persistence.png', dpi=180)
