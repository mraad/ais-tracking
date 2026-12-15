"""Render the first release event and the paired path comparison."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

navy, teal, orange = '#153553', '#00756e', '#ba4c12'
plt.rcParams.update({'text.color': navy, 'axes.labelcolor': navy, 'axes.spines.top': False,
                     'axes.spines.right': False, 'font.size': 11})


def timeline(data):
    t, raw, miss, radius, onset, along, across = data['timeline'].T
    minutes = (t-data['time'])/60
    fig, (a,b) = plt.subplots(2, 1, figsize=(8,4.8), sharex=True, layout='constrained')
    a.set_title('First channel release  /  New York Harbor', loc='left', weight='bold')
    a.plot(minutes, radius, '--', color=navy, label='95% target radius')
    a.plot(minutes, raw, '.-', color=orange, label='Kalman error')
    a.plot(minutes, miss, 'o-', ms=4, color=teal, label='Corrected error')
    a.set_ylabel('Distance (m)')
    a.set_ylim(0, 1.1*max(radius[abs(minutes)<=9].max(),raw[abs(minutes)<=9].max()))
    b.axhline(.5, ls=':', color=navy)
    b.plot(minutes, along, 'o-', ms=4, color=teal, label='Along course')
    b.plot(minutes, across, 's-', ms=4, color=orange, label='Across course')
    b.set(xlim=(-9,9), ylim=(-.04,1.05), ylabel='Break probability', xlabel='Minutes from release')
    for ax in (a,b):
        ax.axvline(0, color=navy, lw=1)
        ax.grid(axis='y', alpha=.2)
        ax.legend(frameon=False, fontsize=9, loc='upper left')
    fig.savefig('docs/engine-timeline.png', dpi=165)


def comparison(p):
    groups = [p, p[p[:,1]==1], p[p[:,2]==1], p[p[:,3]==1]]
    delta = [np.mean(g[:,8]-g[:,6]) if len(g) else np.nan for g in groups]
    fig, ax = plt.subplots(figsize=(8,3.2), layout='constrained')
    ax.set_title('Effect of the channel preference', loc='left', weight='bold')
    ax.barh(range(4), delta, color=[teal if x<0 else orange for x in delta], height=.55)
    ax.axvline(0, color=navy, lw=1)
    ax.set_yticks(range(4), [f'{s} ({len(g):,})' for g,s in zip(groups,
                  ['All windows','Inside at start','Observed exit','Alert release'])])
    ax.set(xlim=(-2.8,6.7), xlabel='Mean energy score difference (m)   ·   Channel minus free')
    ax.invert_yaxis()
    for i,x in enumerate(delta):
        if np.isnan(x):
            ax.text(.12, i, 'No windows', va='center')
            continue
        ax.text(x+np.sign(x)*.12, i, f'{x:+.2f}', va='center', ha='left' if x>0 else 'right')
    fig.savefig('docs/engine-channel.png', dpi=165)


def render(data):
    if 'timeline' in data and 'time' in data:
        timeline(data)
    else:
        print('No scored release. Skipped the timeline. Any existing timeline is from an earlier run.')
    comparison(data['paths'])


if __name__ == '__main__':
    with np.load('output/engine.npz') as data:
        render(data)
