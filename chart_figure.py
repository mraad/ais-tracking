"""Check paired counts and plot target onset rates under matched quiet budgets."""
import csv

import matplotlib.pyplot as plt
import numpy as np

from chart_trial import CASES, DESIGN, FITS, LEVELS, PANEL

METHODS = ('C', 'E', 'F', 'chart')


def rates(rows, domain, case):
    result = []
    for rho in LEVELS:
        fits = [r for r in rows if r['domain'] == domain and r['case'] == case
                and float(r['rho']) == rho]
        assert [int(r['fit']) for r in fits] == list(range(1, FITS+1))
        for r in fits:
            assert int(r['episodes']) == PANEL
            for method in ('C', 'F'):
                assert int(r['chart']) - int(r[method]) == (
                    int(r['chart_added_'+method]) - int(r['chart_removed_'+method]))
            lost = sum(int(r[key]) for key in ('neither', 'lower_only', 'separate_only', 'either'))
            assert int(r['F']) - int(r['C']) == int(r['F_added_C']) - lost
        result.append(np.mean([[int(r[m]) for m in METHODS] for r in fits], axis=0)*100/PANEL)
    return np.array(result)


if __name__ == '__main__':
    with open('docs/chart-trial.csv') as source:
        rows = list(csv.DictReader(source))
    assert len(rows) == len(DESIGN)*len(CASES)*len(LEVELS)*FITS
    fig, axes = plt.subplots(2, 4, figsize=(11, 5.8), layout='constrained', sharex=True, sharey=True)
    for ax, title in zip(axes[0], ('Target alone', 'All streams', 'Shared fault', 'Peers alone')):
        ax.set_title(title)
    for domain, row in zip(DESIGN, axes):
        row[0].set_ylabel(domain.title()+' alerts (%)')
        for case, ax in zip(CASES, row):
            y = rates(rows, domain, case)
            print(domain, case, y.round(2).tolist())
            for values, color, style, name in zip(y.T, ('#26364a', '#8963ae', '#00675e', '#b54423'),
                                                  ('s--', '^:', 'o-', 'D-'),
                                                  ('Individual C', 'Relative E', 'Maximum F', 'Two charts')):
                ax.plot(LEVELS, values, style, ms=4, color=color, label=name)
            ax.spines[['right', 'top']].set_visible(False)
            ax.set_xticks(LEVELS)
            ax.set_ylim(-4, 104)
    fig.legend(*axes[0, 0].get_legend_handles_labels(), loc='outside lower center',
               ncol=4, frameon=False)
    fig.supxlabel('Simultaneous noise correlation', fontsize=11)
    fig.savefig('docs/chart-trial.png', dpi=160)
