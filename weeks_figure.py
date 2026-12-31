"""Plot how often each comparison finds a planted change, averaged over the four ports."""
import csv
from collections import defaultdict

import matplotlib.pyplot as plt
import numpy as np

if __name__ == '__main__':
    found = defaultdict(list)
    with open('docs/weeks.csv') as source:
        for r in csv.DictReader(source):
            found[r['method'], r['change'], float(r['amount'])].append(float(r['detected_pct']))
    assert {len(v) for v in found.values()} == {4}
    styles = {'sliced, positions': ('#d98f7c', 's--'), 'sliced, unraveled tracks': ('#ad4324', 'D-'),
              'grid': ('#7fb3ad', '^--'), 'grid and course': ('#00675e', 'o-')}
    panels = {'northbound reversed': ('Northbound tracks reversed (%)', 100),
              'moved to starboard (m)': ('All tracks moved to starboard (m)', 1),
              'lost in the north': ('Tracks lost in the north (%)', 100)}
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.8), layout='constrained', sharey=True)
    for ax, (change, (label, scale)) in zip(axes, panels.items()):
        for method, (color, style) in styles.items():
            x = sorted(a for m, c, a in found if (m, c) == (method, change))
            y = [np.mean(found[method, 'none', 0])] + [np.mean(found[method, change, a]) for a in x]
            ax.plot([0, *(scale*a for a in x)], y, style, color=color, label=method.capitalize(), ms=5)
        ax.axhline(5, color='#596675', lw=.8, ls=':')
        ax.set(xlabel=label, ylim=(0, 104))
        ax.spines[['right', 'top']].set_visible(False)
    axes[0].set_ylabel('Changes found (%)')
    axes[0].legend(frameon=False, fontsize=9)
    fig.savefig('docs/weeks.png', dpi=160)
