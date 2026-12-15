"""Draw the January 2020 port comparison from the saved aggregate reports."""
import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

DOCS = Path('docs')


def figures():
    with (DOCS/'nine-ports.csv').open() as source:
        data = {(r['port'], r['method']): r for r in csv.DictReader(source)
                if r['lead_s'] == '300' and r['subset'] == 'All'}
    ports = [port for port, method in data if method == 'C' and port != 'All']
    ports.sort(key=lambda p: float(data[p, 'A']['mean_m']), reverse=True)
    y = np.arange(len(ports))
    fig, ax = plt.subplots(figsize=(8, 4.8), layout='constrained')
    for key, label, color, marker, offset in [
            ('A', 'Straight', '#b64b16', 'o', -.16),
            ('B', 'Kalman', '#546079', 's', 0),
            ('C', 'Route', '#007969', 'D', .16)]:
        values = [float(data[p, key]['mean_m']) for p in ports]
        ax.scatter(values, y+offset, color=color, marker=marker, label=label, s=32)
    ax.set_yticks(y, ports)
    ax.invert_yaxis()
    ax.set_xlim(left=0)
    ax.grid(axis='x', alpha=.25)
    ax.set_xlabel('Mean five-minute position error (m)   •   Lower is better')
    ax.legend(loc='lower left', bbox_to_anchor=(0, 1), ncol=3, frameon=False)
    fig.savefig(DOCS/'nine-ports.png', dpi=165)
    plt.close(fig)

    with (DOCS/'nine-intervals.csv').open() as source:
        bounds = {(r['port'], r['comparison']): r for r in csv.DictReader(source)}
    fig, axes = plt.subplots(1, 2, figsize=(8, 4.8), sharey=True, layout='constrained')
    for ax, method, label in zip(axes, 'DE', ['Reported heading', 'Reported course']):
        ax.axvline(0, color='#566274', lw=1, ls='--')
        for i, port in enumerate(ports):
            row = bounds[port, method+'-C_loss']
            low, high, mean = [float(row[k]) for k in ('lower_m','upper_m','mean_m')]
            color = '#007969' if high < 0 else '#596780'
            ax.plot([low, high], [i, i], color=color)
            ax.scatter(mean, i, s=28, color=color)
        ax.set_title(label)
        ax.set_xlabel('Change in loss (m)')
    axes[0].set_yticks(y, ports)
    axes[0].invert_yaxis()
    left = min(ax.get_xlim()[0] for ax in axes)
    right = max(ax.get_xlim()[1] for ax in axes)
    for ax in axes:
        ax.set_xlim(left, right)
    fig.savefig(DOCS/'nine-intervals.png', dpi=165)
    plt.close(fig)


if __name__ == '__main__':
    figures()
