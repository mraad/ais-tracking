"""Plot the five-minute error of the route forecast and of similar past tracks."""
import csv

import matplotlib.pyplot as plt
import numpy as np

if __name__ == '__main__':
    with open('docs/similar.csv') as source:
        rows = [r for r in csv.DictReader(source) if r['starts'] == 'all']
    ports = list(dict.fromkeys(r['port'] for r in rows))
    methods = {'straight': ('Straight ahead', '#b8c0c8'), 'route 2020': ('Route forecast, 2020 history', '#7fb3ad'),
               'route 2023': ('Route forecast, 2023 history', '#00675e'), 'similar': ('Similar tracks, 2023 history', '#ad4324')}
    fig, ax = plt.subplots(figsize=(9, 4.4), layout='constrained')
    for j, (method, (label, color)) in enumerate(methods.items()):
        y = [next(float(r['min5_m']) for r in rows if (r['port'], r['method']) == (port, method)) for port in ports]
        ax.bar_label(ax.bar(np.arange(len(ports)) + (j-1.5)*.2, y, width=.18, color=color, label=label), fmt='%.0f', fontsize=8)
    ax.set_xticks(range(len(ports)), ports)
    ax.set(ylabel='Mean error after 5 minutes (m)', ylim=(0, 420))
    ax.spines[['right', 'top']].set_visible(False)
    ax.legend(frameon=False, ncols=2, loc='upper left')
    fig.savefig('docs/similar.png', dpi=160)
