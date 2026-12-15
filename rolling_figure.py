"""Show quiet calibration and paired differences at eligible test ages."""
import csv
from statistics import mean

import matplotlib.pyplot as plt

from rolling import AGES, MINUTES

with open('docs/rolling.csv') as src:
    quiet = list(csv.DictReader(src))
with open('docs/rolling-events.csv') as src:
    events = list(csv.DictReader(src))

fig, (ax, right) = plt.subplots(1, 2, figsize=(8, 4.1), layout='constrained')
ax.axhspan(.09, .11, color='#daebd6')
for method, label, color, marker in [
        ('full_original_', 'Full, original', '#a84021', 's'),
        ('rolling_original_', 'Rolling, original', '#735293', '^'),
        ('full', 'Full, age fit', '#0d776a', 'x'),
        ('rolling', 'Rolling, one fit', '#215db0', 'o')]:
    ages = MINUTES if method == 'rolling' else AGES
    group = [r for r in quiet if r['method'].startswith(method) and
             (method.endswith('_') or r['method'] == method)]
    rates = [mean(float(r['rate']) for r in group if int(r['age']) == age) for age in ages]
    ax.plot(ages, rates, marker=marker, label=label, color=color, markersize=4)
ax.set(title='Quiet histories', ylabel='New alerts per vessel-hour')
ax.legend(frameon=False, fontsize=8)
right.axhline(0, color='#666', linestyle=':')
for case, label, color, offset in [('turn', 'Turn', '#215db0', -1),
                                    ('shared_bias', 'Position fault', '#a84021', 1)]:
    rows = [r for r in events if r['case'] == case]
    x = [int(r['age'])+offset for r in rows]
    y = [float(r['difference_pp']) for r in rows]
    err = [[abs(float(r[k])-v) for r, v in zip(rows, y)] for k in ('lo', 'hi')]
    right.errorbar(x, y, yerr=err, fmt='o', capsize=3, color=color, label=label)
right.set(title='Rolling minus full', ylabel='Alert difference (percentage points)')
right.legend(frameon=False, fontsize=8)
for panel in (ax, right):
    panel.set_xticks(AGES)
    panel.grid(axis='y', alpha=.2)
fig.supxlabel('Prior reports', fontsize=11)
fig.savefig('docs/rolling.png', dpi=180)
