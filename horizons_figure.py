"""Plot the fixed-horizon check from saved scores."""
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

lead, straight, model, radius, coverage = np.loadtxt(Path('docs/horizons.txt'), skiprows=2).T
fig, ax = plt.subplots(figsize=(8,3.7), layout='constrained')
ax.set_title('New York Harbor  /  Position error by forecast time', loc='left', weight='bold')
ax.plot(lead/60, straight, 'o--', color='#ad4818', label='Straight motion')
ax.plot(lead/60, model, 'o-', color='#006e69', label='Route forecast')
ax.set(xlabel='Minutes ahead', ylabel='Mean distance error (m)', xticks=lead/60, ylim=(0,280))
ax.spines[['top','right']].set_visible(False)
ax.grid(axis='y', alpha=.2)
ax.legend(frameon=False)
fig.savefig('docs/horizons.png', dpi=165)
