"""Compare forecast risk flags with later miss rates on a shared scale."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

from spatial import REGIONS


def draw(tables):
    fig, axes = plt.subplots(1, 3, figsize=(10, 4.3), layout='constrained')
    fig.suptitle('Where did the baseline circle miss?   /   February 14–16', weight='bold')
    for ax, name in zip(axes, REGIONS):
        data = tables[name]
        x, y, n, misses, high, recurrent = data[data[:,2] >= 20].T
        x, y = x.astype(int), y.astype(int)
        image = np.full((np.ptp(y)+1, np.ptp(x)+1), np.nan)
        image[y-y.min(), x-x.min()] = 100*misses/n
        extent = [2*x.min(), 2*x.max()+2, 2*y.min(), 2*y.max()+2]
        layer = ax.imshow(image, origin='lower', extent=extent, interpolation='nearest',
                          vmin=0, vmax=15, cmap='YlOrRd')
        for use, symbol, size, color in [(high > recurrent, 'o', 15, '#13365e'),
                                          (recurrent > 0, 'X', 52, '#102b47')]:
            ax.scatter(2*x[use]+1, 2*y[use]+1, marker=symbol, color=color, s=size,
                       edgecolor='white', linewidth=.45)
        ax.set(title=name, xlabel='East (km)', facecolor='#edf1f4')
        ax.tick_params(labelsize=9)
    axes[0].set_ylabel('North (km)')
    fig.colorbar(layer, ax=axes, shrink=.8, extend='max', label='Misses (%)')
    fig.savefig('docs/spatial.png', dpi=165)
    plt.close(fig)


if __name__ == '__main__':
    with np.load('output/spatial.npz') as tables:
        draw(tables)
