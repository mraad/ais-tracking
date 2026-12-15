"""Plot the temperature sensitivity recorded by adaptive.py."""
from pathlib import Path
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

report = Path('docs/adaptive.txt').read_text().split('January 3–5:')[1]
rows = [re.findall(r'[\d.]+', s) for s in report.splitlines() if s.startswith('T=')]
temperature, exact, low, high, ess = np.asarray(rows, float).T
route = float(re.search(r'Route: .*?mean ([\d.]+)', report)[1])
fig, axes = plt.subplots(1, 2, figsize=(9, 3.8), layout='constrained')
for ax in axes:
    ax.set_xscale('log')
    ax.set_xticks(temperature, [f'{t:g}' for t in temperature])
    ax.set_xlabel('Temperature λ')
    ax.spines[:].set_visible(False)
    ax.set_axisbelow(True)
    ax.grid(axis='y', color='#dde5eb')
    ax.tick_params(length=0)
axes[0].set_title('Mean position error (m)', loc='left', weight='bold')
axes[0].plot(temperature, exact, 'o-', color='#164361', label='Exact calculation')
axes[0].axhline(route, color='#a65125', linestyle='--', label='Full route correction')
axes[0].errorbar(temperature, (high+low)/2, (high-low)/2, fmt='.', capsize=6,
                 color='#008775', label='MPPI · three seeds')
axes[0].legend(frameon=False, fontsize=9)
axes[1].set_title('Effective sample size out of 512', loc='left', weight='bold')
axes[1].plot(temperature, ess, 'o-', color='#008775')
axes[1].set_ylim(0, 590)
for t, count in zip(temperature, ess):
    axes[1].annotate(f'{count:.0f}', (t, count), xytext=(0, 10), textcoords='offset points', ha='center')
fig.savefig('docs/mppi.png', dpi=130)
