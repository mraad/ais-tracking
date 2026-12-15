"""Check the development ledger and plot the six-fit mean effects."""
import csv
import sys

import matplotlib.pyplot as plt
import numpy as np

from correlation_trial import DESIGN, EVENTS, FITS, LEVELS, METHODS, PANEL


def summarize(rows, domain, mode, rho):
    group = [r for r in rows if r['domain'] == domain and float(r['rho']) == rho
             and r['mode'] == ('fixed' if mode == 'local' and not rho else mode)]
    assert len(group) == FITS*len(METHODS)
    for i, r in enumerate(group):
        assert int(r['fit']) == i//3+1 and r['method'] == METHODS[i%3]
        assert int(r['episodes']) == PANEL
        for e in EVENTS:
            assert int(r[e])-int(group[i-i%3][e]) == int(r[e+'_added'])-int(r[e+'_removed'])
    rates = np.array([float(r['rate']) for r in group]).reshape(FITS, 3)/DESIGN[domain][2]
    hits = np.array([[int(r[e]) for e in EVENTS] for r in group]).reshape(FITS, 3, 3)*100/PANEL
    diff = hits[:, 2]-hits[:, 0]
    passed = np.all(abs(rates[:, [0, 2]]-1) <= .1, axis=1)
    if mode == 'matched':
        print('all rate range', rates.min(), rates.max(), 'thresholds',
              np.mean(np.array([float(r['threshold']) for r in group]).reshape(FITS, 3), axis=0))
    print(domain, mode, rho, 'rate', rates.mean(axis=0).round(3), 'pass', passed.sum(),
          'delta', diff.mean(axis=0).round(3), 'sd', diff.std(axis=0, ddof=1).round(3),
          'E-C isolated', round((hits[:, 1, 0]-hits[:, 0, 0]).mean(), 2))
    return np.r_[rates[:, 2].mean(), diff.mean(axis=0)]


if __name__ == '__main__':
    with open('docs/correlation-trial.csv') as source:
        rows = list(csv.DictReader(source))
    if sys.argv[1:] not in ([], ['--matched']):
        raise SystemExit('Usage: python correlation_figure.py [--matched]')
    matched = bool(sys.argv[1:])
    if matched:
        with open('docs/matched-trial.csv') as source:
            rows.extend(csv.DictReader(source))
        series = [('local', 'Fixed threshold'), ('matched', 'Matched threshold')]
    else:
        series = [('fixed', 'Original scale'), ('local', 'Local scale')]
    fig, axes = plt.subplots(2, 3, figsize=(10, 5.6), layout='constrained', sharex=True)
    for ax, title in zip(axes[0], ('Quiet rate / budget', 'Isolated gain (points)', 'Coordinated gain (points)')):
        ax.set_title(title)
    for domain, row in zip(DESIGN, axes):
        row[0].set_ylabel(domain.title(), weight='bold')
        row[0].axhspan(.9, 1.1, color='#d3eee8')
        row[1].axhline(0, color='#23354a', ls='--')
        row[2].axhline(-2, color='#23354a', ls='--')
        for (mode, label), color in zip(series, ('#a44222', '#00675e')):
            data = np.array([summarize(rows, domain, mode, rho) for rho in LEVELS])
            for ax, y in zip(row, data.T):
                ax.plot(LEVELS, y, 's--' if matched and mode == 'local' else 'o-',
                        color=color, label=label, ms=7 if matched and mode == 'local' else 5)
                ax.spines[['right', 'top']].set_visible(False)
                ax.set_xticks(LEVELS)
    axes[0, 0].legend(frameon=False, fontsize=8)
    fig.supxlabel('Simultaneous noise correlation')
    fig.savefig('docs/matched-trial.png' if matched else 'docs/correlation-trial.png', dpi=160)
