"""Show channel geography and the cost of biasing predictions toward it."""
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
import numpy as np

from channels import HALF, STEP, channel_grid

grid = channel_grid(json.loads(Path('output/channels.geojson').read_text()))
a = np.load('output/channel_scores.npy')
fig, (geo, chart) = plt.subplots(1, 2, figsize=(9, 4.6), layout='constrained')
extent = HALF * STEP / 1000
geo.imshow(grid, extent=(-extent, extent, -extent, extent), origin='lower',
           cmap=ListedColormap(['#0d2636', '#61dec4']), interpolation='nearest')
geo.set(xlim=(-17, 17), ylim=(-18, 18), xlabel='East (km)', ylabel='North (km)')
geo.set_title('Mapped channel areas', weight='bold', loc='left')
for x, y, label in [(-4, -7, 'Staten Island'), (11, 2, 'Brooklyn'), (-10, 12, 'New Jersey')]:
    geo.text(x, y, label, color='white', ha='center', fontsize=9)
inside = a[:, 6] == 1
groups = [a, a[inside & (a[:, 7] == 0)], a[inside & (a[:, 7] > 0)]]
delta = [(g[:, 11] - g[:, 8]).mean() for g in groups]
bars = chart.barh([2, 1, 0], delta, height=.45, color=['#007e70', '#007e70', '#b95023'])
chart.bar_label(bars, fmt='%+.2f', padding=4)
chart.set_yticks([2, 1, 0], ['All', 'Stayed inside', 'Exited'])
chart.axvline(0, color='#69808d', lw=1)
chart.set_xlim(-1.55, 4.15)
chart.set_xlabel('Change in energy score (m)\nNegative values indicate improvement')
chart.set_title('Impact of the channel preference', weight='bold', loc='left')
chart.spines[:].set_visible(False)
chart.tick_params(length=0)
fig.savefig('docs/channels.png', dpi=130)
