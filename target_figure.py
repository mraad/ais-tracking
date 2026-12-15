"""Compare target hits, false attribution and their difference on split 8101."""
import csv

import matplotlib.pyplot as plt
import numpy as np

from target_trial import DESIGN, FITS, LEVELS, PANEL, CASES
from target_check import METHODS


def audit(rows):
    assert len(rows) == len(DESIGN)*len(LEVELS)*FITS*len(CASES)
    for domain in DESIGN:
        ratios = []
        for rho in LEVELS:
            for i in range(1, FITS+1):
                group = [r for r in rows if r['domain'] == domain and float(r['rho']) == rho
                         and int(r['fit']) == i]
                assert [r['case'] for r in group] == list(CASES)
                assert len({(r['cut'], r['rate']) for r in group}) == 1
                ratios.append(float(group[0]['rate'])/DESIGN[domain][2])
                for r in group:
                    assert int(r['episodes']) == PANEL
                    for ref in ('C', 'F'):
                        assert int(r['G']) - int(r[ref]) == int(r['added_'+ref])-int(r['removed_'+ref])
        print(domain, 'quiet ratio', min(ratios), max(ratios),
              'passes', sum(.9 <= x <= 1.1 for x in ratios))


if __name__ == '__main__':
    with open('docs/target-trial.csv') as source:
        audit(list(csv.DictReader(source)))
    with open('docs/target-check.csv') as source:
        rows = list(csv.DictReader(source))
    fig, axes = plt.subplots(2, 3, figsize=(10, 5.5), layout='constrained', sharex=True, sharey='col')
    for ax, title in zip(axes[0], ['Target alone (%)', 'Peers alone (%)', 'Difference (points)']):
        ax.set_title(title)
    for domain, row in zip(DESIGN, axes):
        row[0].set_ylabel(domain.title(), weight='bold')
        series = {}
        for ax, case in zip(row, ('isolated', 'peers_only', 'separation')):
            group = [r for r in rows if r['domain'] == domain and r['case'] == case]
            assert [float(r['rho']) for r in group] == list(LEVELS)
            series[case] = np.array([[float(r[m]) for m in METHODS] for r in group])
            for y, color, style, name in zip(series[case].T, ('#26364a', '#b54423', '#00675e'),
                                             ('s--','D:', 'o-'),
                                             ('Individual C', 'Maximum F', 'Target check G')):
                ax.plot(LEVELS, y, style, ms=5, color=color, label=name)
            ax.set_xticks(LEVELS)
            ax.spines[['top', 'right']].set_visible(False)
        np.testing.assert_allclose(series['isolated'] - series['peers_only'], series['separation'])
        for ax in row[:2]:
            ax.set_ylim(-4, 104)
        row[2].axhline(0, ls='--', color='#777777', lw=.8)
    fig.legend(*axes[0, 0].get_legend_handles_labels(), loc='outside lower center',
               ncol=3, frameon=False)
    axes[1, 1].set_xlabel('Simultaneous noise correlation', fontsize=11)
    fig.savefig('docs/target-trial.png', dpi=160)
