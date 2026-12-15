"""Frozen spatial forecasts for moving AIS reports on February 14–16, 2023."""
from collections import defaultdict
from pathlib import Path

import numpy as np

from adaptive import cell_statistics, cells, kriging_scale
from february import error_scales, previous_groups
from forecast_data import quantile_loss
from paths import corrected
from policy import load_history
from study_data import load_february
from trends import cluster_scores, discoveries, trend

REGIONS = ('New York', 'Los Angeles', 'Houston')
METHODS = ('Baseline', 'Cell', 'Kriging')


def scales(keys, errors, target):
    return error_scales(keys, errors)[tuple(target.T)]


def local_factors(train, ratios, target):
    """Compare unsmoothed and kriged log scales on the same forecast cells."""
    stats = cell_statistics(train, ratios)
    sites, group, counts, values, supported = stats
    means = np.bincount(group, weights=values) / counts
    lookup = {tuple(site): np.exp(m) for site, m in zip(sites[supported], means[supported])}
    fallback = np.exp(np.average(means, weights=counts))
    target_cells = cells(target)
    direct = [lookup.get(tuple(site), fallback) for site in target_cells]
    smooth = kriging_scale(stats, target_cells)
    return np.column_stack((np.ones(len(target)), direct, smooth))


def hotspots(history):
    """Score only past days. Omit sparse cells rather than filling gaps with zero."""
    series = defaultdict(list)
    for data, ratios in history:
        for site, z in cluster_scores(cells(data), ratios > 1, minimum=20).items():
            series[site].append(z)
    tests = {k: trend(z) for k, z in series.items() if len(z) >= 8}
    recurrent = {k for k in tests if np.sum(np.array(series[k]) >= 1.96) >= 3}
    return tests, recurrent, discoveries(tests)


def interval(rows):
    """Bootstrap paired differences in mean quantile loss by segment within day."""
    rng = np.random.default_rng(42)
    total = np.zeros((2000, 3))
    for day in rows:
        _, index = np.unique(day[:, 0], return_inverse=True)
        sums = np.zeros((index.max()+1, 3))
        np.add.at(sums, index, np.column_stack((day[:, 6:8]-day[:, 5:6], np.ones(len(day)))))
        picks = rng.integers(len(sums), size=(len(total), len(sums)))
        total += sums[picks].sum(axis=1)
    differences = total[:, :2]/total[:, 2:]
    paired = np.column_stack((differences, differences[:,1]-differences[:,0]))
    return np.quantile(paired, [.025, .975], axis=0).T


def evaluate(name):
    train = np.vstack([load_history(name, d) for d in (1,2)])
    days = [load_february(name, d) for d in range(1,17)]
    keys = [previous_groups(a) for a in days]
    errors = [corrected(train, a) for a in days]
    history = []
    for i in range(3, 13):
        base = scales(np.vstack(keys[i-3:i]), np.concatenate(errors[i-3:i]), keys[i])
        moving = keys[i][:,0] == 1
        history.append((days[i][moving], errors[i][moving]/base[moving]))

    # Fit local multipliers on Feb 4–10. Reserve Feb 11–13 for radius calibration.
    past, ratios = zip(*history[:7])
    target = np.vstack(days[10:])
    target_keys = np.vstack(keys[10:])
    moving = target_keys[:,0] == 1
    factors = np.ones((len(target), len(METHODS)))
    factors[moving] = local_factors(np.vstack(past), np.concatenate(ratios), target[moving])
    n = sum(map(len, days[10:13]))
    calibration = np.concatenate(errors[10:13])
    radii = np.column_stack([scales(target_keys[:n], calibration/f[:n], target_keys[n:])*f[n:]
                             for f in factors.T]) * target[n:,6:7]
    distance = np.concatenate(errors[13:])*target[n:,6]
    losses = quantile_loss(radii-distance[:,None])
    # Segment, distance, three radii and three paired losses.
    rows = np.column_stack((target[n:,1], distance, radii, losses))
    daily = np.split(rows, np.cumsum([len(a) for a in days[13:15]]))
    masks = [k[:,0] == 1 for k in keys[13:]]
    daily = [a[mask] for a, mask in zip(daily, masks)]
    pooled = np.vstack(daily)
    lines = [name, 'Day N | coverage_pct/radius_m/loss_m ' + ' '.join(METHODS)]
    for label, a in zip(('14','15','16','All'), [*daily, pooled]):
        hits = 100*(a[:,1:2] <= a[:,2:5]).mean(axis=0)
        stats = zip(hits, a[:,2:5].mean(axis=0), a[:,5:].mean(axis=0))
        lines.append(f'{label} {len(a)} ' + ' '.join(f'{h:.2f}/{r:.3f}/{q:.3f}' for h,r,q in stats))
    comparisons = ['Cell minus baseline', 'Kriging minus baseline', 'Kriging minus cell']
    for comparison, (low, high) in zip(comparisons, interval(daily)):
        lines.append(f'{comparison} loss, 95% interval: {low:+.3f} to {high:+.3f} m')

    tests, recurrent, passed = hotspots(history)
    lines.append(f'Trend tests {len(tests)}, recurrent {len(recurrent)}, FDR passes {len(passed)}')
    locations = cells(target[n:][moving[n:]])
    misses = pooled[:,1] > pooled[:,2]
    cutoff = np.quantile(factors[:n, 2][moving[:n]], .75)
    high = factors[n:,2][moving[n:]] >= cutoff
    for name, use in [('Upper scale', high), ('Lower scale', ~high)]:
        lines.append(f'{name}: {misses[use].sum()}/{use.sum()} misses')
    for label, group in [('Recurrent', recurrent), ('Other tested', tests.keys()-recurrent),
                         ('Untested', set(map(tuple,locations))-tests.keys())]:
        use = np.array([tuple(site) in group for site in locations])
        lines.append(f'{label}: {misses[use].sum()}/{use.sum()} misses')
    sites, first, group, counts = np.unique(locations, axis=0, return_index=True,
                                             return_inverse=True, return_counts=True)
    summary = np.column_stack((sites, counts, np.bincount(group, weights=misses),
                               high[first], [tuple(k) in recurrent for k in sites]))
    return lines, summary


if __name__ == '__main__':
    reports, summaries = zip(*(evaluate(name) for name in REGIONS))
    result = '\n\n'.join('\n'.join(lines) for lines in reports)+'\n'
    print(result)
    Path('docs/spatial.txt').write_text(result)
    np.savez('output/spatial.npz', **dict(zip(REGIONS, summaries)))
