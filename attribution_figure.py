"""Plot alert composition, keeping mixed and missing markers visible."""
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

rows = Path('docs/attribution.txt').read_text().split('\nAll\n')[1].splitlines()[1:6]
counts = np.array([row.split(' | ')[2:4] for row in rows], int)
totals = counts.sum(0)
fig, ax = plt.subplots(figsize=(8.5, 3.4), layout='constrained')
left = np.zeros(2)
for i, color, name in [(2, '#187766', 'Receiver only'), (3, '#264662', 'Heading only'),
                       (4, '#be6324', 'Both'), (1, '#b9ccd8', 'Neither'), (0, '#e5e9ed', 'Unknown')]:
    share = counts[i] / totals * 100
    ax.barh([1, 0], share, left=left, height=.58, color=color, label=name)
    for y, x, width in zip([1, 0], left, share):
        if width >= 6:
            ax.text(x+width/2, y, f'{width:.0f}%', ha='center', va='center',
                    color='white' if i >= 2 else '#152737', weight='bold')
    left += share
ax.set_yticks([1,0], [f'Along course\n{totals[0]:,} alerts', f'Across course\n{totals[1]:,} alerts'])
ax.set_xlim(0, 100)
ax.set_title('What coincided with Miami alerts?', weight='bold', loc='left', pad=38)
ax.legend(ncols=5, frameon=False, loc='lower left', bbox_to_anchor=(0, 1), fontsize=9, columnspacing=1)
ax.set_xlabel('Share of alert onsets (%) · January 2009')
ax.tick_params(length=0)
ax.spines[:].set_visible(False)
fig.savefig('docs/attribution.png', dpi=140)
