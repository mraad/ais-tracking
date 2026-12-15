"""Summarize repeated calibrations on the same development panel."""
import csv

import matplotlib.pyplot as plt
import numpy as np

from development import DESIGN, EVENTS, METHODS, PANEL, REPEATS


if __name__ == '__main__':
    with open('docs/development.csv') as source:
        rows = list(csv.DictReader(source))
    fig, axes = plt.subplots(2, 2, figsize=(9, 5.7), layout='constrained', sharex=True)
    colors = ('#00675e', '#426599', '#a44222')
    for (domain, (_, _, budget)), (left, right) in zip(DESIGN.items(), axes):
        rates, hits = {}, {}
        for method in METHODS:
            group = [r for r in rows if r['domain'] == domain and r['method'] == method]
            assert [int(r['repeat']) for r in group] == list(range(1, REPEATS+1))
            rates[method] = np.array([float(r['verification_rate']) for r in group])/budget
            hits[method] = np.array([[int(r[e]) for e in EVENTS] for r in group])
            print(domain, method, np.round(hits[method].mean(axis=0)*100/PANEL, 2))
        delta = (hits['F']-hits['C'])*100/PANEL
        print('mean, SD', delta.mean(axis=0), delta.std(axis=0, ddof=1))
        passed = np.array([abs(rates[m]-1) <= .1+1e-12 for m in 'CF'])
        print('passes', passed.sum(axis=1), passed.all(axis=0).sum())
        x = np.arange(1, REPEATS+1)
        left.axhspan(.9, 1.1, color='#d3eee8')
        for m, color in zip('CF', colors[1:]):
            left.plot(x, rates[m], 'o-', ms=4, color=color, label=m)
        left.set(ylabel=domain.title()+' rate / budget')
        right.axhline(0, color='#23354a', lw=1)
        right.axhline(-2, color='#23354a', ls='--', lw=1)
        for e, y, color in zip(EVENTS, delta.T, colors):
            right.plot(x, y, 'o-', ms=4, color=color, label=e.title())
        right.set(ylabel='F minus C (points)')
    axes[0, 0].set_title('Fresh quiet histories')
    axes[0, 1].set_title('Fixed event panel')
    for ax in axes.flat:
        ax.spines[['right', 'top']].set_visible(False)
        ax.set_xticks([1, 5, 10, 15, 20])
    for ax in axes[1]:
        ax.set_xlabel('Calibration repeat')
        ax.legend(loc='upper center', bbox_to_anchor=(.5, -.24), ncol=3, frameon=False)
    fig.savefig('docs/development.png', dpi=160)
