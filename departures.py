"""Compare frozen five-minute exit forecasts on later New York Harbor dates."""
from pathlib import Path

import numpy as np

from adaptive import neighbors
from channels import contains, outside
from engine import Tracker
from paths import MINUTES, observed_path
from replay_engine import fit
from study_data import archive_tracks


def historical_exits(settings):
    ids, origins, velocity, paths = settings.history
    inside = np.flatnonzero(contains(settings.grid, origins))
    # Keep original locations. Translating a path could create a spurious crossing.
    exits = outside(settings.grid, origins[inside, None, None, :], paths[inside]) > 0
    keep = inside[exits]
    return ids[keep], origins[keep], velocity[keep]


def repeated_exit(history, pos, velocity):
    ids, origins, speeds = history
    near = neighbors(origins, speeds, pos, velocity)
    return len(np.unique(ids[near])) >= 2


def turn(velocity, truth):
    final = (truth[-1] - truth[-2])/60
    speed = np.linalg.norm(final)
    return speed >= 1 and velocity @ final <= np.cos(np.deg2rad(30))*np.linalg.norm(velocity)*speed


def cases(settings, history, segments):
    rows = []
    grid = settings.grid
    for segment, (_, t, xy) in enumerate(segments):
        tracker = Tracker(settings, t[0], xy[0], t[1], xy[1])
        next_start = -np.inf
        for i in range(2, len(t)):
            tracker.observe(t[i], xy[i])
            if i < 3 or not contains(grid, xy[i]):
                continue
            proposal = tracker.paths()
            if proposal is None or proposal.channel is None:
                continue
            pos, v = xy[i], tracker.velocity
            straight = outside(grid, pos, (MINUTES[:, None]*v)[None])[0] > 0
            crossing = outside(grid, pos, proposal.free-pos) > 0
            route = proposal.weights @ crossing >= .5
            repeat = repeated_exit(history, pos, v)
            truth = observed_path(t, xy, i)
            if truth is None:
                continue
            exit_seen = outside(grid, pos, (truth-pos)[None])[0] > 0
            separate = t[i] >= next_start
            if separate:
                next_start = t[i] + MINUTES[-1]
            rows.append((segment, separate, proposal.released, straight, repeat, route,
                         exit_seen, not exit_seen and turn(v, truth)))
    return np.array(rows, dtype=int).reshape(-1, 8)


# The first six columns describe the forecast or sample. Only the last two use later fixes.
SEGMENT, SEPARATE, ALERT, STRAIGHT, REPEAT, ROUTE, EXIT, TURN = range(8)
MODELS = {'constant': (), 'alert': (ALERT,), 'straight': (STRAIGHT,), 'repeat': (REPEAT,),
          'route': (ROUTE,), 'geography': (ROUTE, REPEAT), 'combined': (ROUTE, REPEAT, ALERT)}


def probabilities(train, test, features):
    """Estimate exit frequencies on the calibration day with one pseudo-count per outcome."""
    def bins(a):
        return a[:, list(features)] @ (2**np.arange(len(features)))

    key = bins(train)
    n = 2**len(features)
    counts = np.bincount(key, minlength=n)
    hits = np.bincount(key, weights=train[:, EXIT], minlength=n)
    rates = (hits+1)/(counts+2)
    rates[counts == 0] = (hits.sum()+1)/(counts.sum()+2)
    return rates[bins(test)]


def scores(train, test):
    return np.column_stack([(probabilities(train, test, features)-test[:, EXIT])**2
                            for features in MODELS.values()])


def paired_intervals(train, days):
    """Resample whole segments within each day, holding calibration fixed."""
    rng = np.random.default_rng(42)
    totals = np.zeros((2000, len(MODELS)+1))
    for a in days:
        _, group = np.unique(a[:, SEGMENT], return_inverse=True)
        sums = np.zeros((group.max()+1, totals.shape[1]))
        np.add.at(sums, group, np.column_stack((scores(train,a), np.ones(len(a)))))
        picks = rng.integers(len(sums), size=(len(totals), len(sums)))
        totals += sums[picks].sum(axis=1)
    means = dict(zip(MODELS, (totals[:,:-1]/totals[:, -1:]).T))
    for left, right in [('route','alert'), ('geography','alert'), ('combined','geography')]:
        low, high = np.quantile(means[left]-means[right], [.025,.975])
        yield f'{left} minus {right}: {low:+.6f} to {high:+.6f}'


def report(train, days):
    lines = ['New York | Calibration Feb 10 | Test Feb 11-13, 2023',
             'Mean Brier score | windows exits ' + ' '.join(MODELS)]
    pooled = np.vstack(days)
    separate = pooled[pooled[:, SEPARATE] == 1]
    for label, a in zip(['11','12','13','All','Nonoverlap'], [*days, pooled, separate]):
        values = ' '.join(f'{x:.6f}' for x in scores(train,a).mean(axis=0))
        lines.append(f'{label} {len(a)} {a[:,EXIT].sum()} {values}')
    for name, a in [('All', pooled), ('Nonoverlap', separate)]:
        alert, straight, repeat, route = a[:, ALERT:ROUTE+1].T.astype(bool)
        lines.append(name+' | windows exits in-channel-turns')
        for label, use in [('total', alert | ~alert), ('alert', alert), ('straight', straight),
                           ('repeat', repeat), ('route', route), ('route+repeat', route & repeat),
                           ('alert+route', alert & route), ('alert-no-route', alert & ~route),
                           ('alert+route+repeat', alert & route & repeat)]:
            lines.append(f'{label} {use.sum()} {a[use,EXIT].sum()} {a[use,TURN].sum()}')
    lines.append('Paired 95% segment bootstrap intervals | Brier differences')
    lines.extend(paired_intervals(train, days))
    return '\n'.join(lines)+'\n'


def alert_chart(days):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt

    rows = np.vstack(days)
    alerts = rows[rows[:, ALERT] == 1]
    fig, ax = plt.subplots(figsize=(8, 3.2), layout='constrained')
    ax.set_title('What followed a high change probability?', loc='left', weight='bold')
    for i, group in enumerate([alerts[alerts[:, ROUTE] == k] for k in (1, 0)]):
        if not len(group):
            ax.text(0, i, 'No windows', va='center')
            continue
        for col, shift, color, label in [(EXIT, -.16, '#00756e', 'Mapped crossing'),
                                         (TURN, .16, '#34507c', 'In-channel turn')]:
            count = group[:, col].sum()
            rate = 100*count/len(group)
            ax.barh(i+shift, rate, .28, color=color, label=label if i == 0 else None)
            ax.text(rate+1, i+shift, f'{rate:.1f}%  ({count}/{len(group)})', va='center')
    ax.set_yticks([0,1], ['Route predicts exit', 'Route stays inside'])
    ax.set(xlim=(0,80), xlabel='Share of alert windows (%)', ylim=(1.5,-.55))
    ax.spines[['top','right']].set_visible(False)
    ax.legend(loc='lower right', frameon=False)
    fig.savefig('docs/departures.png', dpi=165)
    plt.close(fig)


if __name__ == '__main__':
    settings = fit()
    history = historical_exits(settings)
    days = [cases(settings, history, archive_tracks(d, 2)['New York']) for d in range(10,14)]
    summary = report(days[0], days[1:])
    alert_chart(days[1:])
    print(summary)
    Path('docs/departures.txt').write_text(summary)
