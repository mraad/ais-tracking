"""Show how many exact matches G must skip after a reporting gap."""
import csv

import matplotlib.pyplot as plt
import numpy as np

from recovery import FITS, GAPS, LEVELS, WAITS

with open('docs/recovery.csv') as src:
    rows = [r for r in csv.DictReader(src) if r['case'] == 'quiet' and r['method'] == 'G']

fig, axes = plt.subplots(1, 2, figsize=(7.4, 3.9), sharey=True, layout='constrained')
for ax, gap, title in zip(axes, GAPS, ('Four peers miss three fixes', 'Target misses three fixes')):
    ax.axhspan(.9, 1.1, color='#d2eacf')
    for rho, color, marker in zip(LEVELS, ('#464646', '#007c78', '#4c65aa', '#bd421f'), 'xs^o'):
        rates = np.array([[float(r['rate'])/.1 for r in rows if r['gap'] == gap
                           and float(r['rho']) == rho and int(r['wait']) == w] for w in WAITS])
        assert rates.shape == (4, FITS)
        ax.plot(WAITS, rates.mean(axis=1), marker=marker, color=color, label=f'{rho:.1f}')
    ax.set(yscale='log', xticks=list(WAITS), title=title)
    ax.grid(axis='y', alpha=.2)
axes[0].set_yticks([.25, .5, 1, 2, 5, 10, 20, 40], ['0.25', '0.5', '1', '2', '5', '10', '20', '40'])
axes[0].set_ylabel('Quiet alert rate / budget')
axes[1].legend(title='Correlation', frameon=False, ncol=2, fontsize=8)
fig.supxlabel('Complete updates scored with C before G resumes', fontsize=11)
fig.savefig('docs/recovery.png', dpi=180)
