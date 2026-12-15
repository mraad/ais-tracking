"""Compare the Miami error shift with held-out uncertainty results."""
from pathlib import Path
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

diagnostics = Path('docs/diagnose.txt').read_text()
days, tail = np.array(re.findall(r'Day (\d+): .*?tail=([\d.]+)%', diagnostics), float).T
report = Path('docs/february.txt').read_text().split('\n\n')[-1]
rows = re.findall(r'^([\w ]+): coverage ([\d.]+)%, radius ([\d.]+) m, loss ([\d.]+) m$', report, re.M)
fig, (a, b) = plt.subplots(1, 2, figsize=(9, 4.1), layout='constrained')
a.plot(days, tail, color='#164866', marker='o', markersize=3.5)
a.axvspan(9, 14, color='#eedccf', alpha=.7)
a.set_xticks([1, 8, 15, 22, 31])
a.set_ylim(bottom=0)
a.set_title('Miami · January 2009', loc='left', weight='bold')
a.set_ylabel('Moving reports with large errors (%)')
a.set_xlabel('Day of month')
names, cover, radius, loss = zip(*rows)
bars = b.barh(names, np.array(radius, float), color=['#164866']+['#aec2cc']*4+['#008574'])
b.bar_label(bars, labels=[f'{float(r):.1f}' for r in radius], padding=3, fontsize=9)
b.invert_yaxis()
b.set_xlim(0, 201)
b.set_title('Miami · February 4–6, 2023', loc='left', weight='bold')
b.set_xlabel('Mean forecast radius (m)')
for ax, axis in [(a, 'y'), (b, 'x')]:
    ax.set_axisbelow(True)
    ax.grid(axis=axis, color='#d6e2e9')
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0)
fig.savefig('docs/february.png', dpi=135)
