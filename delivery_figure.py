"""Plot new quiet alerts relative to the planned vessel-hour budget."""
import csv

import matplotlib.pyplot as plt

with open('docs/delivery.csv') as src:
    quiet = {(r['schedule'], int(r['max_age']), float(r['rho'])):
             sum(int(r[f'onsets_{i}']) for i in range(1, 7)) / 6
             / (int(r['episodes']) / 60 * .1)
             for r in csv.DictReader(src) if r['case'] == 'quiet' and r['method'] == 'G'}

fig, ax = plt.subplots(figsize=(7.2, 3.8), layout='constrained')
for name, age, label, color, marker in [
        ('peer_delay', 10, '5 s late, reuse', '#b83b23', 'o'),
        ('peer_gap', 0, 'Peer gap, exact', '#905197', 's'),
        ('target_gap', 0, 'Target gap, exact', '#135997', '^'),
        ('peer_delay', 0, '5 s late, fallback', '#008674', 'x'),
        ('sync', 0, 'Synchronized', '#343a40', '+')]:
    x = [0, .2, .5, .8]
    ax.plot(x, [quiet[name, age, rho] for rho in x], marker=marker, color=color, label=label)
ax.set(yscale='log', xticks=x, xlabel='Simultaneous noise correlation',
       ylabel='Quiet alert rate / budget', title='Target check G during report delays and gaps')
ax.set_yticks([.25, 1, 3, 10, 30, 100, 300], ['0.25', '1', '3', '10', '30', '100', '300'])
ax.grid(axis='y', alpha=.25)
ax.axhline(1, ls=':', color='gray')
ax.legend(loc='center left', bbox_to_anchor=(1, .5), frameon=False)
fig.savefig('docs/delivery.png', dpi=180)
