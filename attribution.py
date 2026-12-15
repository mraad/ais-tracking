"""Compare position-only change alerts with Miami receiver and heading reports."""

import argparse
from pathlib import Path

import numpy as np

from miami import daily_tracks
from tracking import breaks, components, innovations


def markers(extra):
    previous, current = extra[1:-1], extra[2:]
    a, b = previous[:, 1], current[:, 1]
    valid = ((a >= 0) & (a < 360) & (b >= 0) & (b < 360)
             & (previous[:, 3] >= 0) & (current[:, 3] >= 0))
    turn = np.abs((b-a+180) % 360 - 180) >= 5
    switch = previous[:, 3] != current[:, 3]
    return np.where(valid, switch.astype(int) + 2*turn, -1)


def events(extra, t, xy):
    dt = np.diff(t)
    velocity = np.diff(xy[:-1], axis=0) / dt[:-1, None]
    use = (np.linalg.norm(velocity, axis=1) >= 1) & (dt[:-1] == 60) & (dt[1:] == 60)
    if not use.any():
        return
    pred, _, z = innovations(t, xy, sigma=5, q=.002)
    label = markers(extra)
    edges = np.flatnonzero(np.diff(np.r_[False, use, False]))
    for start, end in edges.reshape(-1, 2):
        if end-start < 4:
            continue
        pair = components(velocity[start:end], z[start:end])
        along, cross = (breaks(x) for x in pair.T)
        high = np.maximum(along, cross) >= .5
        onset = high & ~np.r_[False, high[:-1]]
        # Exclude three warm-up reports and continuing alerts from the comparison.
        for j in range(3, len(pair)):
            i = start+j
            status = (1 if along[j] >= cross[j] else 2) if onset[j] else (-1 if high[j] else 0)
            yield (t[i+2], extra[i+2, 2], *pred[i], label[i], status,
                   abs(pair[j, 0]) >= abs(pair[j, 1]), np.linalg.norm(pair[j]) >= 10)


def peer_flags(rows):
    """Nearest other vessel at the same timestamp, within 3 km of the forecast."""
    rows = np.asarray(rows, dtype=float)
    flags = np.full(len(rows), -1)
    order = np.argsort(rows[:, 0])
    for group in np.split(order, np.flatnonzero(np.diff(rows[order, 0])) + 1):
        if len(group) < 2:
            continue
        a = rows[group]
        distance = np.sum((a[:, None, 2:4] - a[None, :, 2:4])**2, axis=2)
        distance[a[:, None, 1] == a[None, :, 1]] = np.inf
        nearest = distance.argmin(axis=1)
        ok = distance.min(axis=1) <= 3000**2
        flags[group[ok]] = a[nearest[ok], 7]
    return flags


def counts(segments):
    rows = np.array([row for track in segments for row in events(*track)])
    table = np.zeros((5, 3, 2, 3), int)
    if len(rows):
        peers = peer_flags(rows)
        use = rows[:, 5] >= 0
        labels, status, raw = rows[use, 4:7].astype(int).T
        np.add.at(table, (labels+1, status, raw, peers[use]+1), 1)
    return table


def report(name, table):
    lines = [name, 'Group | below | along onset | cross onset | peer large / available onsets']
    for label, group in zip(('Unknown', 'Neither', 'Receiver only', 'Heading only', 'Both'), table):
        below, along, cross = group.sum(axis=(1, 2))
        peer = group[1:].sum(axis=(0, 1))
        lines.append(f'{label} | {below} | {along} | {cross} | {peer[2]}/{peer[1:].sum()}')
    receiver, heading = table[2:4, 1:].sum(axis=-1)
    for method, r, h in [('Detector', receiver[0].sum(), heading[1].sum()),
                          ('Current error', receiver[:, 1].sum(), heading[:, 0].sum())]:
        if receiver.sum() and heading.sum():
            balanced = .5 * (r/receiver.sum() + h/heading.sum())
            lines.append(f'{method}: receiver {r}/{receiver.sum()}, heading {h}/{heading.sum()}, '
                         f'balanced agreement {balanced:.2%}')
    return lines


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('geodatabase', type=Path)
    args = parser.parse_args()
    daily = np.array([counts(day) for day in daily_tracks(args.geodatabase, diagnostics=True)])
    lines = []
    for label, group in [('January 1–14', daily[:14]), ('January 15–31', daily[14:]), ('All', daily)]:
        lines.extend(report(label, group.sum(axis=0)))
    Path('docs/attribution.txt').write_text('\n'.join(lines)+'\n')
    print(*lines, sep='\n')
