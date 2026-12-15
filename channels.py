"""Compare channel-aware rollouts and held-out lateral outcome frequencies."""

import json
from pathlib import Path

import numpy as np
from matplotlib.path import Path as Ring

from forecast_data import day_data
from harbor import project
from paths import branches, lateral_class, library, paired_plans, path_controls, plan, score, windows

STEP = 10
HALF = 2400


def channel_grid(collection):
    """Rasterize the channel union on a 10 m grid centered at the harbor origin."""
    if collection.get('exceededTransferLimit') or not collection.get('features'):
        raise ValueError('Empty or incomplete channel layer')
    grid = np.zeros((2*HALF, 2*HALF), bool)
    for feature in collection['features']:
        geom = feature['geometry']
        polygons = geom['coordinates']
        if geom['type'] == 'Polygon':
            polygons = [polygons]
        elif geom['type'] != 'MultiPolygon':
            raise ValueError('Expected polygon geometry')
        for polygon in polygons:
            rings = []
            for ring in polygon:
                lon, lat = np.asarray(ring)[:, :2].T
                rings.append(np.column_stack(project(lon, lat)) / STEP + HALF)
            x, y = np.maximum(0, np.floor(rings[0].min(0)).astype(int))
            right, top = np.minimum(2*HALF, np.ceil(rings[0].max(0)).astype(int))
            if right <= x or top <= y:
                continue
            points = np.indices((top-y, right-x))[::-1].reshape(2, -1).T + [x+.5, y+.5]
            inside = Ring(rings[0]).contains_points(points)
            for hole in rings[1:]:
                inside &= ~Ring(hole).contains_points(points)
            grid[y:top, x:right] |= inside.reshape(top-y, right-x)
    if not grid.any():
        raise ValueError('Channel data does not intersect the harbor grid')
    return grid


def contains(grid, points):
    x, y = np.moveaxis(np.floor(points / STEP).astype(int) + HALF, -1, 0)
    if np.any((x < 0) | (x >= 2*HALF) | (y < 0) | (y >= 2*HALF)):
        raise ValueError('Forecast exceeds channel grid')
    return grid[y, x]


def outside(grid, pos, paths):
    """Count minutes outside the channel by sampling every 15 seconds."""
    delta = np.diff(paths, axis=1, prepend=np.zeros_like(paths[:, :1]))
    locations = paths[:, :, None] - delta[:, :, None] * np.array([.75, .5, .25, 0])[:, None]
    return (~contains(grid, pos + locations)).sum(axis=(1, 2)) / 4


def channel_plans(grid, pos, v, routes, controls):
    if grid is None or not contains(grid, pos):
        return plan(v, routes, controls)[0], None
    return paired_plans(v, routes, controls, lambda samples: outside(grid, pos, samples))


def cases(history, day):
    for _, pos, v, truth in windows(day_data(day)):
        match = branches(history, pos, v)
        if match is None:
            continue
        routes, prob = match
        raw = np.zeros(3)
        raw[lateral_class(routes[:, -1], v)] = prob
        outcome = np.eye(3)[lateral_class(truth[-1], v)]
        yield pos, v, truth, routes, prob, raw, outcome


def fit_frequency(raw, actual):
    """Fit one shrinkage coefficient toward calibration-period prevalence."""
    prior = actual.mean(axis=0)
    diff = raw - prior
    denominator = np.sum(diff**2)
    gain = np.clip(np.sum(diff * (actual - prior)) / denominator, 0, 1) if denominator else 0
    return prior, gain


def brier(pred, actual):
    return ((pred - actual)**2).sum(axis=1).mean()


def report(rows, prior, gain):
    a = np.array(rows)
    raw, outcome = a[:, :3], a[:, 3:6]
    adjusted = prior + gain * (raw - prior)
    lines = [f'{len(a)} matches, Brier prior {brier(prior, outcome):.4f}, '
             f'raw {brier(raw, outcome):.4f}, adjusted {brier(adjusted, outcome):.4f}']
    for name, pred in [('Raw', raw), ('Adjusted', adjusted)]:
        hit = pred.argmax(1) == outcome.argmax(1)
        lines.append(f'{name} top class: confidence {pred.max(1).mean():.2%}, accuracy {hit.mean():.2%}')
    multi = (raw > 0).sum(axis=1) > 1
    if multi.any():
        lines.append(f'Multiple branches ({multi.sum()}): raw Brier {brier(raw[multi], outcome[multi]):.4f}, '
                     f'adjusted {brier(adjusted[multi], outcome[multi]):.4f}')
    inside = a[a[:, 6] == 1]
    lines.append(f'{len(inside)} channel starts, observed exits {(inside[:, 7] > 0).mean():.2%}')
    for label, group in [('All', a), ('Channel', inside), ('Stayed', inside[inside[:, 7] == 0]),
                         ('Exited', inside[inside[:, 7] > 0])]:
        if not len(group):
            continue
        e0, end0, out0, e1, end1, out1 = group[:, 8:].mean(axis=0)
        lines.append(f'{label} ({len(group)}): energy {e0:.2f} -> {e1:.2f} m, '
                     f'endpoint {end0:.2f} -> {end1:.2f} m, outside {out0:.3f} -> {out1:.3f} min')
    return lines


def main():
    grid = channel_grid(json.loads(Path('output/channels.geojson').read_text()))
    history = library([day_data(d) for d in range(1, 6)])
    fit = np.array([case[-2:] for d in (6, 7, 8) for case in cases(history, d)])
    prior, gain = fit_frequency(fit[:, 0], fit[:, 1])
    lines = [f'Calibration n={len(fit)}, prior {prior.round(4)}, gain {gain:.4f}']
    controls = path_controls()
    combined = []
    for day in (9, 10, 11):
        rows = []
        for pos, v, truth, routes, prob, raw, outcome in cases(history, day):
            baseline, constrained = channel_plans(grid, pos, v, routes, controls)
            start = constrained is not None
            if not start:
                constrained = baseline
            row = [*raw, *outcome, start, outside(grid, pos, truth[None])[0]]
            for paths in (baseline, constrained):
                row.extend([*score(paths, prob, truth), prob @ outside(grid, pos, paths)])
            rows.append(row)
        combined.extend(rows)
        lines.extend([f'January {day}', *report(rows, prior, gain)])
    lines.extend(['January 9–11', *report(combined, prior, gain)])
    Path('docs/channels.txt').write_text('\n'.join(lines) + '\n')
    np.save('output/channel_scores.npy', combined)
    print(*lines, sep='\n')


if __name__ == '__main__':
    main()
