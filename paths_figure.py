"""Compare the first three-branch forecast with its observed continuation."""

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

with np.load('output/branches.npz') as data:
    straight, routes, planned, truth, prob = [data[k] for k in data.files]


def draw(ax, path, **style):
    x, y = np.vstack(([0, 0], path)).T
    ax.plot(x, y, **style)


fig, axes = plt.subplots(1, 2, figsize=(9, 4.6), layout='constrained', sharex=True, sharey=True)
colors = ['#007f73', '#cb5819', '#7454b5']
for ax, paths, name in zip(axes, (routes, planned), ('Historical paths', 'MPPI paths')):
    draw(ax, straight, color='#8c9aa3', linestyle='--', label='Straight')
    for path, color, weight in zip(paths, colors, prob):
        draw(ax, path, color=color, marker='o', markersize=4, lw=2, label=f'{weight:.0%}')
    draw(ax, truth, color='#142a39', linestyle=':', lw=2.6, marker='x', label='Observed')
    ax.set_title(name, loc='left', weight='bold')
    ax.set_xlabel('East displacement (m)')
    ax.set_aspect('equal', adjustable='box')
    ax.spines[:].set_visible(False)
    ax.grid(color='#dee7ec')
    ax.set_axisbelow(True)
axes[0].set_ylabel('North displacement (m)')
fig.legend(*axes[0].get_legend_handles_labels(), loc='outside lower center', ncol=5, frameon=False)
fig.savefig('docs/paths.png', dpi=135)
