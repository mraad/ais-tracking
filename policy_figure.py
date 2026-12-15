"""Show the effects of updating uncertainty and selecting a path model."""
from pathlib import Path
import re

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

report = Path('docs/policy.txt').read_text()
coverage = re.findall(r'Overall .*?coverage ([\d.]+)% -> ([\d.]+)%', report)
energy = re.findall(r'All .*?MPPI policy ([\d.]+), selected ([\d.]+)', report)
fig, axes = plt.subplots(1, 2, figsize=(9, 4.3), layout='constrained', sharey=True)
names = ['New York', 'Los Angeles', 'Houston', 'Miami*']
for ax, rows, title, labels in [
    (axes[0], coverage, 'Next-report coverage (%)', ('Fixed', 'Recent')),
    (axes[1], energy, 'Five-minute energy score (m)', ('All matches', 'Selected'))]:
    for i, color in enumerate(['#274766', '#00816c']):
        y = np.arange(4) + (i-.5)*.36
        values = np.array(rows, float)[:, i]
        bars = ax.barh(y, values, height=.31, color=color, label=labels[i])
        ax.bar_label(bars, fmt='%.1f', fontsize=9, padding=4)
    ax.set_yticks(np.arange(4), names)
    ax.set_xlim(0, ax.get_xlim()[1]*1.13)
    ax.set_title(title, weight='bold', loc='left', pad=34)
    ax.legend(frameon=False, loc='lower left', bbox_to_anchor=(0,1), ncol=2)
    ax.spines[:].set_visible(False)
    ax.grid(axis='x', color='#dbe4ea')
    ax.set_axisbelow(True)
    ax.tick_params(length=0)
axes[0].invert_yaxis()
axes[0].axvline(95, linestyle=':', color='#b86326', ymax=1, linewidth=1)
fig.supxlabel('* Miami uses 2009 reports. The other regions use 2023 test data. Lower energy scores are better.', fontsize=10)
fig.savefig('docs/policy.png', dpi=135)
