"""Check the January 2009 Miami residual shift without exporting vessel identifiers."""

import argparse
from pathlib import Path

import numpy as np

from adaptive import guidance, moving
from forecast_data import from_tracks
from miami import daily_tracks
from policy import load_miami_2009


def observations(day, segments, train):
    data = from_tracks(segments)
    goal, matched = guidance(train, data)
    rows = []
    start = 0
    for extra, t, xy in segments:
        end = start + len(t) - 2
        a = data[start:end]
        dt = np.diff(t)
        v = a[:, 4:6]
        speed = np.linalg.norm(v, axis=1)
        use = moving(a)
        z = a[:, 7:9]
        norm = np.linalg.norm(z, axis=1)
        corrected = np.linalg.norm(z-goal[start:end], axis=1)
        along = np.sum(v*z, axis=1) / np.maximum(speed, 1e-9)
        cell = np.floor(a[:, 2:4]/2000).astype(int)
        rows.append(np.column_stack((np.full(len(a), day), extra[2:, 2], dt[:-1], dt[1:],
                                     extra[1:-1, 3], extra[2:, 3], speed, cell, norm, corrected,
                                     along, a[:, 6], matched[start:end]))[use])
        start = end
    return np.vstack(rows)


def summarize(a):
    day, token, prev, gap, old, new, speed, x, y, norm, corrected, along, sd, matched = a.T
    early = day <= 7
    late = (day >= 9) & (day <= 14)
    regular = (prev == 60) & (gap == 60)
    large = norm >= 10
    report = ['Moving reports. Tail = uncorrected length >= 10 forecast SDs.']
    def line(label, use):
        if not use.any():
            return
        report.append(f'{label}: n={use.sum()}, vessels={len(np.unique(token[use]))}, '
                      f'raw p95={np.quantile(norm[use], .95):.2f}, corrected p95={np.quantile(corrected[use], .95):.2f}, '
                      f'raw mean={np.mean((norm*sd)[use]):.1f} m, tail={large[use].mean():.2%}')
    for i in range(1, 32):
        line(f'Day {i}', day == i)
    for period, mask in [('Jan 1–7', early), ('Jan 9–14', late), ('Jan 15–31', day >= 15)]:
        line(period, mask)
        for label, subset in [('60/60', regular), ('after gap', prev > 60), ('current gap', gap > 60),
                              ('same receiver type', old == new), ('changed receiver type', old != new),
                              ('prior 1–3 m/s', speed < 3), ('prior 3–7 m/s', (speed >= 3) & (speed < 7)),
                              ('prior 7+ m/s', speed >= 7), ('no match', matched == 0)]:
            line(label, mask & subset)
        for label, selection in [('b to r', (old == 0) & (new == 1)),
                                 ('r to b', (old == 1) & (new == 0)), ('same', old == new)]:
            use = mask & regular & selection
            if use.any():
                signed = along[use] * sd[use]
                report.append(f'60/60 {label}: {use.sum()} reports, tail {large[use].mean():.2%}, '
                              f'median signed along-track error {np.median(signed):.1f} m')
        use = mask & large
        share = np.mean(np.abs(along[use]) >= .9*norm[use])
        report.append(f'Large errors with at least 90% of length along prior course: {share:.2%}')
    for name, keys in [('Vessel', token[:, None]), ('Cell', np.column_stack((x, y))),
                       ('Vessel, cell and prior speed band', np.column_stack((token,x,y,np.digitize(speed,[3,7]))))]:
        _, group = np.unique(keys, axis=0, return_inverse=True)
        n = group.max()+1
        counts = [np.bincount(group[period & regular], minlength=n) for period in (early, late)]
        keep = np.minimum(*counts) >= 10
        report.append(f'{name}, 60/60, >=10 per period, {keep.sum()} shared groups')
        for period in (early, late):
            m = period & regular
            tails = np.bincount(group[m & large], minlength=n)
            rates = tails[keep] / np.bincount(group[m], minlength=n)[keep]
            report.append(f'Equal-weight tail {rates.mean():.2%}')
    use = late & regular
    sites, group, count = np.unique(np.column_stack((x[use], y[use])), axis=0,
                                    return_inverse=True, return_counts=True)
    rate = np.bincount(group, weights=large[use])/count
    supported = np.flatnonzero(count >= 100)
    report.append(f'Jan 9–14, 60/60: {len(supported)} supported 2 km cells, '
                  f'tail range {rate[supported].min():.2%} to {rate[supported].max():.2%}')
    for k in supported[rate[supported].argsort()[::-1][:3]]:
        east, north = sites[k]*2+1
        report.append(f'Center ({east:g}, {north:g}) km: {count[k]} reports, tail {rate[k]:.2%}')
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('geodatabase', type=Path)
    args = parser.parse_args()
    train = np.vstack([load_miami_2009(d) for d in (1,2)])
    data = np.vstack([observations(i, segments, train)
                      for i, segments in enumerate(daily_tracks(args.geodatabase, diagnostics=True), 1)])
    lines = summarize(data)
    Path('docs/diagnose.txt').write_text('\n'.join(lines)+'\n')
    print(*lines[31:], sep='\n')
