"""Plot the error of forecasts from similar past tracks."""
import csv

import matplotlib.pyplot as plt
import numpy as np

if __name__ == '__main__':
    with open('docs/unraveled.csv') as source:
        rows = list(csv.DictReader(source))
    ports = list(dict.fromkeys(r['port'] for r in rows))
    methods = {'straight ahead': ('Straight ahead', '#b8c0c8'), 'sliced, no order': ('Sliced, no order', '#ad4324'),
               'sliced, lifted by time': ('Sliced, lifted by time', '#00675e'),
               'position by position': ('Position by position', '#26364a')}
    fig, ax = plt.subplots(figsize=(9, 4.2), layout='constrained')
    for j, (method, (label, color)) in enumerate(methods.items()):
        y = [next(float(r['mean_m']) for r in rows if (r['port'], r['method']) == (port, method)) for port in ports]
        ax.bar(np.arange(len(ports)) + (j-1.5)*.2, y, width=.18, color=color, label=label)
    ax.set_xticks(range(len(ports)), ports)
    ax.set(ylabel='Mean error after 15 minutes (m)')
    ax.spines[['right', 'top']].set_visible(False)
    ax.legend(frameon=False, ncols=2)
    fig.savefig('docs/unraveled.png', dpi=160)
