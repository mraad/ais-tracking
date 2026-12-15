"""Display the equal-power boundary and a four-peer example."""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from signal_loss import boundary, gain, power


if __name__ == '__main__':
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(9, 4.3), layout='constrained')
    p = np.linspace(0., 1., 301)
    ticks = np.arange(5)/4
    teal, rust, ink = '#00675e', '#a44222', '#23354a'
    ax.fill_between(p, boundary(4, p), 1, color='#d3eee8')
    ax.fill_between(p, 0, boundary(4, p), color='#f9e3d7')
    ax.plot(p, boundary(4, p), color=ink)
    ax.scatter(ticks[:-1], boundary(4, ticks[:-1]), color=ink, zorder=3)
    ax.scatter([1], [1], facecolor='white', edgecolor=ink, clip_on=False, zorder=3)
    ax.text(.035, .89, 'Higher power', color=teal, weight='bold')
    ax.text(.47, .26, 'Lower power', color=rust, weight='bold')
    ax.set(title='A   Full subtraction vs individual', xlabel='Affected peer weight', ylabel='Quiet error correlation',
           xlim=(0, 1), ylim=(0, 1), yticks=[0, .2, .55, .8, 1])
    ax.set_xticks(ticks, ['0%', '25%', '50%', '75%', '100%'])
    ax.set_yticklabels(['0', '0.20', '0.55', '0.80', '1'])
    bx.axhline(100*power(2), color=ink, ls='--', label='Individual')
    for rho, color in [(0, rust), (.5, '#426599'), (.9, teal)]:
        values = [100*power(2*x) for x in gain(4, ticks, rho)]
        bx.plot(range(5), values, color=color, marker='o', label=f'ρ = {rho:g}')
    bx.set(title='B   Shift of two standard deviations', xlabel='Affected peers out of four',
           ylabel='Detection probability (%)', xticks=range(5), ylim=(0, 104))
    bx.legend(frameon=False, loc='upper right', fontsize=9)
    for axis in (ax, bx):
        axis.spines[['top', 'right']].set_visible(False)
        axis.set_axisbelow(True)
        axis.grid(axis='y', alpha=.18)
    fig.savefig(Path('docs/signal-loss.png'), dpi=170)
