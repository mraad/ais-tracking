"""Plot how many peers changed and when they changed relative to the target."""
import csv

import matplotlib.pyplot as plt
import numpy as np

from stagger import DESIGN, LEVELS, METHODS, schedules


if __name__ == '__main__':
    with open('docs/stagger.csv') as source:
        rows = list(csv.DictReader(source))
    fig, axes = plt.subplots(2, 2, figsize=(10, 6.8), layout='constrained', sharey=True)
    colors = ('#26364a', '#ad4324', '#00675e', '#744e9c')
    times = ('early', 'arriving', 'same', 'departing', 'late')
    for domain, (left, right), n in zip(DESIGN, axes, (4, 6)):
        data = {}
        for r in rows:
            if r['domain'] != domain:
                continue
            value = float(r['separation'])
            assert np.isclose(value, float(r['hit_pct'])-float(r['false_pct']))
            key = (float(r['rho']), r['method'], int(r['peers']), r['timing'])
            assert key not in data
            data[key] = value
        assert len(data) == len(list(schedules(n)))*len(METHODS)*len(LEVELS)
        for rho, color, marker in zip(LEVELS, colors, ('s', 'D', '^', 'o')):
            y = [data[rho, 'G', k, 'same' if k else 'none'] for k in range(n+1)]
            left.plot(range(n+1), y, marker+'-', color=color, label=f'ρ = {rho:g}', ms=5)
        left.set(xticks=range(n+1), ylabel=domain.title()+' separation (points)')
        x = np.arange(len(times))
        for j, (method, color) in enumerate(zip(METHODS, colors)):
            y = [data[.8, method, n, t] for t in times]
            right.bar(x + (j-1)*.25, y, width=.24, color=color, label=method)
        right.set_xticks(x, ['Early', 'Wave\nin', 'Same', 'Wave\nout', 'Late'])
        for ax in (left, right):
            ax.axhline(0, color='#596675', lw=.8)
            ax.spines[['right', 'top']].set_visible(False)
            ax.set_ylim(-69, 91)
    axes[0, 0].set_title('G when peers change at target onset')
    axes[0, 1].set_title('All peers change at correlation 0.8')
    axes[1, 0].set_xlabel('Number of changing peers')
    axes[1, 1].set_xlabel('Peer timing relative to target')
    axes[0, 0].legend(ncol=2, loc='lower left', frameon=False)
    axes[0, 1].legend(ncol=3, loc='upper center', frameon=False)
    fig.savefig('docs/stagger.png', dpi=160)
