"""Render the two geographic comparisons from their aggregate reports."""
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

reports = Path('docs/regions.txt').read_text().split('New York 2020 to')[0] + Path('docs/miami.txt').read_text()
one = re.findall(r'Kalman ([\d.]+) m, corrected ([\d.]+) m', reports)
five = re.findall(r'straight ([\d.]+), historical ([\d.]+), MPPI ([\d.]+)', reports)
labels = ['New York', 'Los Angeles', 'Houston', 'Miami*']
fig, axes = plt.subplots(1, 2, figsize=(9, 5.1), layout='constrained', sharey=True)
for ax, values, names, title in [
        (axes[0], one, ['Kalman', 'Corrected'], 'Mean next-report error (m)'),
        (axes[1], five, ['Straight', 'Historical', 'MPPI'], 'Five-minute energy score (m)')]:
    height = .72 / len(names)
    for i, color in enumerate(['#b85d2b', '#244566', '#007f73'][-len(names):]):
        offset = (i - (len(names)-1)/2) * height
        bars = ax.barh(np.arange(4)+offset, np.array(values, float)[:, i], height=height*.9,
                       color=color, label=names[i])
        ax.bar_label(bars, fmt='%.1f', padding=4, fontsize=9)
    ax.set_xlim(0, ax.get_xlim()[1] * 1.17)
    ax.set_title(title, weight='bold', loc='left', pad=32)
    ax.set_yticks(np.arange(4), labels)
    ax.legend(frameon=False, ncols=len(names), columnspacing=.8, fontsize=9, loc='lower left', bbox_to_anchor=(0, 1))
    ax.tick_params(length=0)
    ax.grid(axis='x', color='#dbe4ea')
    ax.set_axisbelow(True)
    ax.spines[:].set_visible(False)
axes[0].invert_yaxis()
fig.supxlabel('* Miami includes all vessel types from 2009. Other regions use cargo and tanker reports from 2020.', fontsize=10)
fig.savefig('docs/regions.png', dpi=140)
