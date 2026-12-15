"""Evaluate elapsed-time Bayesian alerts against a fixed future heading interval."""

from pathlib import Path

import numpy as np

from forecast_data import split_segments
from regions import BOXES
from tracking import breaks
from policy import load_miami_2009


def heading_change(t, heading):
    """Absolute angular change after 60 s. Reject invalid headings and long gaps."""
    end = np.searchsorted(t, t + 60)
    result = np.full(len(t), np.nan)
    valid = (heading >= 0) & (heading < 360)
    bad = np.cumsum(~valid | np.r_[False, np.diff(t) > 120])
    i = np.flatnonzero((end < len(t)) & valid)
    i = i[bad[end[i]] == bad[i]]
    j = end[i]
    fraction = (t[i] + 60 - t[j-1]) / (t[j] - t[j-1])
    arc = (heading[j] - heading[j-1] + 180) % 360 - 180
    result[i] = np.abs((heading[j-1] + fraction*arc - heading[i] + 180) % 360 - 180)
    return result


def compare_day(data):
    rows = []
    for a in split_segments(data):
        if len(a) < 3:
            continue
        t = a[:, 0]
        change = heading_change(t, a[:, 10])
        interval = np.r_[np.inf, np.diff(t)]
        use = (np.linalg.norm(a[:, 4:6], axis=1) >= 1) & (interval <= 120) & np.isfinite(change)
        if not use.any():
            continue
        cols = [interval, change >= 5]
        for times in (None, t):
            high = np.maximum(*(breaks(z, times=times) for z in a[:, 7:9].T)) >= .5
            onset = high & ~np.r_[False, high[:-1]]
            cols.extend([high, onset])
        rows.append(np.column_stack(cols)[use])
    return np.vstack(rows) if rows else np.empty((0, 6))


def report(name, rows):
    lines = [f'{name}: {len(rows)} eligible starts']
    for label, group in [('All', rows), ('Up to 60 s', rows[rows[:, 0] <= 60]),
                         ('61–120 s', rows[rows[:, 0] > 60])]:
        if not len(group):
            continue
        change = group[:, 1].astype(bool)
        for method, col in [('Reports', 2), ('Seconds', 4)]:
            below = group[:, col] == 0
            onset = group[:, col+1] == 1
            def rate(mask):
                if not mask.any():
                    return 'n/a'
                return f'{change[mask].sum()}/{mask.sum()} ({change[mask].mean():.2%})'
            lines.append(f'{label}, {method}: onset {rate(onset)}, below {rate(below)}')
    return lines


if __name__ == '__main__':
    lines = []
    for name in [*BOXES, 'Miami']:
        days = []
        for d in (range(15, 32) if name == 'Miami' else range(12, 15)):
            if name == 'Miami':
                data = load_miami_2009(d)
            else:
                with np.load(f'output/study_2023_{d}.npz') as archive:
                    data = archive[name]
            days.append(compare_day(data))
        lines.extend(report(name, np.vstack(days)))
        print(*lines[-7:], sep='\n', flush=True)
    Path('docs/timed.txt').write_text('\n'.join(lines)+'\n')
