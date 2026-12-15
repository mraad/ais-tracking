"""Show follow-up rates for the cells selected on January 1."""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

data = np.loadtxt('docs/cells.csv', delimiter=',', skiprows=1, dtype=int)
x, y, n, segments, misses, n2, segments2, misses2 = data.T
selected = np.flatnonzero((n >= 20) & (segments >= 2) & (10 * misses >= n))
order = selected[np.argsort(-y[selected])]
fig, ax = plt.subplots(figsize=(8, 4.8), layout='constrained')
for offset, count, total, support, label, color in [
        (-.18, misses, n, segments, 'Jan 1', '#224867'),
        (.18, misses2, n2, segments2, 'Jan 2', '#008577')]:
    rates, labels = [], []
    for i in order:
        valid = total[i] >= 20 and support[i] >= 2
        rates.append(100 * count[i] / total[i] if valid else 0)
        labels.append(f'{count[i]}/{total[i]}' if valid else 'Low support')
    bars = ax.barh(np.arange(len(order)) + offset, rates, height=.32, label=label, color=color)
    ax.bar_label(bars, labels=labels, padding=4, fontsize=9)
ax.set_yticks(np.arange(len(order)), [f'{x[i]:+}, {y[i]:+}' for i in order])
ax.invert_yaxis()
ax.set_xlabel('Reports outside the 95% forecast circle (%)')
ax.set_ylabel('Cell center · east, north (km)')
ax.set_title('Where did large forecast errors recur?', loc='left', weight='bold', pad=36)
ax.legend(frameon=False, loc='lower left', bbox_to_anchor=(0, 1), ncol=2)
ax.set_xlim(0, ax.get_xlim()[1] * 1.18)
ax.spines[:].set_visible(False)
ax.set_axisbelow(True)
ax.grid(axis='x', color='#dce5ea')
fig.savefig('docs/field.png', dpi=145)
