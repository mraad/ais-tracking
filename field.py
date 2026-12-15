"""Compare two days of AIS forecasts and test spatial recurrence."""

import csv
from collections import defaultdict
from pathlib import Path

import numpy as np

from harbor import evaluate, extract, summarize
from tracking import R95


def follow_up(t, xy, probability, *, control=False):
    """Compare the old and latest velocities at the next two reports."""
    high = probability >= .5
    selected = ~high if control else high & ~np.r_[False, high[:-1]]
    events = np.flatnonzero(selected) + 2
    counts = np.zeros(4, int)
    velocity = np.diff(xy, axis=0) / np.diff(t)[:, None]
    for i in events:
        if i + 2 >= len(t):
            counts[3] += 1
            continue
        dt = t[i+1:i+3] - t[i-1]
        paths = xy[i-1] + velocity[i-2:i, None, :] * dt[None, :, None]
        old, new = np.linalg.norm(paths - xy[i+1:i+3], axis=2)
        counts[0 if np.all(new < old) else 1 if np.all(old < new) else 2] += 1
    return counts


def peer_matches(tracks, history=None):
    """Compare signed errors with a recent peer or a prior-day route match."""
    for track_id, (start, t, xy, velocity, z) in enumerate(tracks):
        if history is None:
            # Overlap excludes disjoint segments from the same vessel.
            others = [track for track in tracks if track[1] is not t
                      and track[0] <= t[-1] and start <= track[1][-1]]
            radius, tolerance = 3000, 2
        else:
            others = history
            radius, tolerance = 500, 1
        if not others:
            continue
        positions, speeds, errors = (np.vstack([track[k] for track in others]) for k in (2, 3, 4))
        moving = np.linalg.norm(speeds, axis=1) >= 1
        for i in np.flatnonzero(np.linalg.norm(velocity, axis=1) >= 1):
            eligible = moving & (np.linalg.norm(speeds - velocity[i], axis=1) <= tolerance)
            if history is None:
                recent = np.zeros_like(moving)
                offset = 0
                for _, times, *_ in others:
                    j = np.searchsorted(times, t[i], side='right') - 1
                    if j >= 0 and t[i] - times[j] <= 120:
                        recent[offset+j] = True
                    offset += len(times)
                eligible &= recent
            distance = np.linalg.norm(positions - xy[i], axis=1)
            distance[~eligible] = np.inf
            j = distance.argmin()
            if distance[j] <= radius:
                yield track_id, i, z[i], errors[j]


def peer_errors(tracks, history=None):
    return [(target, peer) for _, _, target, peer in peer_matches(tracks, history)]


def comparison(pairs, label):
    lines = [f'{label} matches: {len(pairs)}']
    if pairs:
        target, peer = np.array(pairs).transpose(1, 0, 2)
        lines.append(f'Aligned error vectors: {np.sum((target * peer).sum(1) > 0)}')
        lines.append(f'Mean squared standardized distance, solo {np.mean(target**2)*2:.3f}, '
                     f'peer-subtracted {np.mean((target-peer)**2)*2:.3f}')
    return lines


def study(tracks):
    metrics, peers, cells, misses = [], [], [], []
    counts = np.zeros(4, int)
    controls = np.zeros(4, int)
    for _, t, xy in tracks:
        frames, scores = evaluate(t, xy)
        metrics.append(scores)
        probability = frames[:, 6:].max(axis=1)
        counts += follow_up(t, xy, probability)
        controls += follow_up(t, xy, probability, control=True)
        velocity = np.diff(xy[:-1], axis=0) / np.diff(t[:-1])[:, None]
        z = (xy[2:] - frames[:, 3:5]) * R95 / frames[:, 5:6]
        peers.append((t[0], t[2:], frames[:, 3:5], velocity, z))
        cells.extend(map(tuple, np.floor(xy[2:] / 2000).astype(int)))
        misses.append(scores[:, 3] == 0)
    report = summarize(metrics)
    moving = np.linalg.norm(np.vstack([track[3] for track in peers]), axis=1) >= 1
    dt, _, error, covered, _, _ = np.vstack(metrics).T
    worst = error.argmax()
    report.append(f'Largest Kalman error {error[worst]:.1f} m after {dt[worst]:g} s, '
                  f'{error[worst]**2 / (error @ error):.1%} of squared error')
    report.append(f'Kalman 99th percentile {np.quantile(error, .99):.1f} m, '
                  f'{(error > 500).sum()} errors above 500 m')
    for label, mask in [('Moving', moving), ('Slow', ~moving), ('Above 90 s', dt > 90), ('Up to 90 s', dt <= 90)]:
        if mask.any():
            report.append(f'{label}: {mask.sum()} forecasts, coverage {covered[mask].mean():.2%}')
    report.append('New / old / mixed / incomplete: ' + ' / '.join(map(str, counts)))
    report.append('Below threshold, new / old / mixed / incomplete: ' + ' / '.join(map(str, controls)))
    report.extend(comparison(peer_errors(peers), 'Recent peer'))
    return report, cells, misses, peers


def spatial(cells, misses, candidates=None):
    """Test the largest qualifying cell rate against within-track rotations."""
    index = defaultdict(list)
    tracks = defaultdict(set)
    segments = np.repeat(np.arange(len(misses)), list(map(len, misses)))
    for i, (cell, segment) in enumerate(zip(cells, segments, strict=True)):
        index[cell].append(i)
        tracks[cell].add(segment)
    flags = np.concatenate(misses)
    stats = {key: (len(ids), len(tracks[key]), int(flags[ids].sum())) for key, ids in index.items()}
    eligible = [k for k, (n, s, _) in stats.items() if n >= 20 and s >= 2]
    test = eligible if candidates is None else [k for k in eligible if k in candidates]
    if not test:
        return stats, [], 'No supported cells to test'
    def peak(values):
        return max(values[index[k]].mean() for k in test)

    observed = peak(flags)
    rng = np.random.default_rng(2023)
    exceed = 0
    for _ in range(999):
        shuffled = np.concatenate([np.roll(m, rng.integers(len(m))) for m in misses])
        exceed += peak(shuffled) >= observed
    high = [k for k in test if flags[index[k]].mean() >= .10]
    return stats, high, (f'{len(eligible)} supported cells, {len(test)} tested, {len(high)} at or above 10%, '
                         f'peak {observed:.1%}, rotation p={(1+exceed)/1000:.3f}')


def main():
    lines, tables = [], []
    candidates = history = None
    for day in (1, 2):
        audit = defaultdict(int)
        report, cells, misses, peers = study(extract(20, day, audit))
        report.append(f"Screened transitions above 20 m/s: {audit['speed']}, gap only: {audit['gap_only']}")
        if history is not None:
            report.extend(comparison(peer_errors(peers, history), 'Prior day route'))
        history = peers
        stats, candidates, result = spatial(cells, misses, candidates)
        lines.extend([f'January {day}', *report, result, ''])
        tables.append(stats)
    adjacent = [((x, y), neighbor) for x, y in candidates
                for neighbor in [(x+1, y), (x, y+1)] if neighbor in candidates]
    lines.append(f'Recurring high cells with a shared edge: {len(adjacent)} pairs')
    for pair in adjacent:
        lines.append(' and '.join(f'({2*x+1}, {2*y+1}) km' for x, y in pair))
    with open('docs/cells.csv', 'w', newline='') as out:
        writer = csv.writer(out)
        writer.writerow(['east_km', 'north_km', 'n1', 'segments1', 'misses1', 'n2', 'segments2', 'misses2'])
        for x, y in sorted(set(tables[0]) | set(tables[1])):
            writer.writerow([2*x+1, 2*y+1, *tables[0].get((x,y), (0,0,0)), *tables[1].get((x,y), (0,0,0))])
    Path('docs/field.txt').write_text('\n'.join(lines))
    print(*lines, sep='\n')


if __name__ == '__main__':
    main()
