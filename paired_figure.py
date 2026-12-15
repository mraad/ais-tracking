"""Plot decision changes per 100 paired episodes in the two pilot studies."""
import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


def panel(ax, domain, method, cases):
    with Path(f'docs/{domain}-pairs.csv').open() as source:
        rows = {r['case']: r for r in csv.DictReader(source) if r['alternative'] == method}
    y = np.arange(len(cases))
    for key, sign, color in [('removed', -1, '#a44825'), ('added', 1, '#00776c')]:
        rates = [100*int(rows[k][key])/int(rows[k]['n']) for k in cases]
        bars = ax.barh(y, np.array(rates)*sign, color=color, height=.5, label=key.capitalize())
        ax.bar_label(bars, labels=[f'{r:g}' for r in rates], padding=4, fontsize=9)
    ax.set_yticks(y, cases.values())
    ax.invert_yaxis()
    ax.axvline(0, color='#34465b', lw=.8)
    ax.set_xticks([])
    ax.tick_params(length=0)
    for spine in ax.spines.values():
        spine.set_visible(False)


if __name__ == '__main__':
    fig, axes = plt.subplots(2, 1, figsize=(7.6, 5.2), layout='constrained')
    panel(axes[0], 'ais', 'relative_path', {'steady': 'Steady', 'turn': 'One turn',
        'shared_bias': 'Shared offset', 'group_turn': 'Group turn'})
    axes[0].set_xlim(-78, 20)
    axes[0].set_title('Vessels   |   Peer subtraction versus individual detection', loc='left', fontsize=11)
    panel(axes[1], 'county', 'local', {'quiet': 'Quiet', 'isolated': 'Isolated shift',
        'wave': 'Arriving wave', 'stopped': 'Stopped wave'})
    axes[1].set_xlim(-8, 4)
    axes[1].set_title('Counties   |   Regional prior versus fixed prior', loc='left', fontsize=11)
    fig.suptitle('Changed decisions per 100 trials', weight='bold')
    axes[1].legend(loc='upper center', bbox_to_anchor=(.5, 0), ncol=2, frameon=False)
    fig.savefig('docs/paired-decisions.png', dpi=165)
