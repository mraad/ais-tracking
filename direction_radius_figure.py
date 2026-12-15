"""Compare five-minute radius estimates across the four ports."""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

if __name__ == '__main__':
    blocks = Path('docs/direction-radius.txt').read_text().strip().split('\n\n')
    names = [block.splitlines()[0] for block in blocks]
    fig, ax = plt.subplots(figsize=(7.5, 4), layout='constrained')
    for i, (label, color) in enumerate([('Below 5°', '#16726b'), ('At least 5°', '#ac4d18'),
                                        ('Missing', '#596780')]):
        rows = [block.splitlines()[2+i].split() for block in blocks]
        values = [float(row[-1]) for row in rows]
        bars = ax.barh(np.arange(len(names)) + (i-1)*.25, values, .22, color=color, label=label)
        ax.bar_label(bars, labels=[f'{v:.0f}' + ('*' if int(row[1]) < 100 else '')
                                   for row,v in zip(rows, values)], padding=4)
    ax.set_yticks(np.arange(len(names)), names)
    ax.invert_yaxis()
    ax.margins(x=.13)
    ax.legend(loc='lower left', bbox_to_anchor=(0, 1), ncol=3, frameon=False)
    ax.set_xlabel('Five-minute radius (m)     * Pooled fallback')
    fig.savefig('docs/direction-radius.png', dpi=160)
