"""Plot Miami endpoint error by the direction information at forecast time."""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

if __name__ == '__main__':
    lines = Path('docs/direction.txt').read_text().split('\n\n')[0].splitlines()
    rows = [line.split(' | ') for line in lines[-3:]]
    errors = np.array([values.split() for _, _, values in rows], float)
    fig, ax = plt.subplots(figsize=(7, 3.5), layout='constrained')
    y = np.arange(3)
    for offset, col, label, color in [(-.19, 0, 'Current tracker', '#146080'),
                                       (.19, 3, 'Combined direction', '#b94c20')]:
        bars = ax.barh(y+offset, errors[:, col], height=.34, color=color, label=label)
        ax.bar_label(bars, fmt='%.1f', padding=3)
    ax.set_yticks(y, [f'{label.replace(" deg", "°")}\n{int(n):,} windows' for label,n,_ in rows])
    ax.invert_yaxis()
    ax.set_xlim(0, 320)
    ax.set_xlabel('Mean five-minute position error (m)')
    ax.set_title('Heading and course at forecast time', loc='left', pad=32)
    ax.legend(loc='lower left', bbox_to_anchor=(0, 1), ncol=2, frameon=False)
    fig.savefig('docs/direction.png', dpi=160)
