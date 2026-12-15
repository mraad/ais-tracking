"""Plot planning probabilities from the two design tables."""
import csv

import matplotlib.pyplot as plt


if __name__ == '__main__':
    fig, (left, right) = plt.subplots(1, 2, figsize=(9, 4), layout='constrained', sharey=True)
    with open('docs/study-power.csv') as source:
        rows = [r for r in csv.DictReader(source) if float(r['difference']) == 0
                and float(r['distance']) == .02 and float(r['calibration_sd']) == .0025]
    for n, color in zip((5000, 32000, 64000), ('#a44222', '#426599', '#00675e')):
        left.plot([100*float(r['discordance']) for r in rows],
                  [100*float(r[f'power_{n}']) for r in rows], 'o-', color=color, label=f'{n:,} pairs')
    with open('docs/quiet-power.csv') as source:
        quiet = list(csv.DictReader(source))
    for ratio, color in [('1', '#00675e'), ('2', '#a44222')]:
        values = [r for r in quiet if r['variance_ratio'] == ratio]
        right.plot([int(r['expected']) for r in values],
                   [100*float(r['pass_probability']) for r in values], 'o-', color=color,
                   label=f'Variance / mean = {ratio}')
    left.set(title='A   Paired detection test', xlabel='Detector disagreement (%)',
             ylabel='Probability of passing one check (%)', ylim=(0, 104))
    right.set(title='B   Quiet rate check', xlabel='Expected onsets per sample',
              xticks=[100, 1000, 2000, 4000])
    for ax in (left, right):
        ax.axhline(98, color='#23354a', ls='--', lw=1)
        ax.legend(loc='lower left', frameon=False)
        ax.spines[['right', 'top']].set_visible(False)
    fig.savefig('docs/study-power.png', dpi=160)
