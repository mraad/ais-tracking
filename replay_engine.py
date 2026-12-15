"""Replay February 10 after freezing all settings on earlier dates."""
import json
from pathlib import Path

import numpy as np

from channels import channel_grid, outside
from engine import Settings, Tracker
from forecast_data import quantile_loss
from paths import MINUTES, observed_path, score
from policy import load_history
from study_data import archive_tracks, load_february


def fit(name='New York'):
    history = [load_history(name, d) for d in range(1, 6)]
    recent = [load_february(name, day) for day in range(7, 10)]
    grid = None
    if name == 'New York':
        grid = channel_grid(json.loads(Path('output/channels.geojson').read_text()))
    return Settings.fit(history, recent, grid)


def replay(settings, segments):
    fixes, paths = [], []
    example = None
    for _, t, xy in segments:
        track = Tracker(settings, t[0], xy[0], t[1], xy[1])
        timeline = []
        for i in range(2, len(t)):
            moving = np.linalg.norm(track.velocity) >= 1
            prior_large = track.large
            ev = track.observe(t[i], xy[i])
            pred = ev.forecast
            raw = np.linalg.norm(xy[i]-pred.raw)
            fixes.append((moving, prior_large, raw, ev.error, pred.radius, pred.matches,
                          ev.probabilities is not None, ev.onset, ev.direction == 'along'))
            timeline.append((t[i], raw, ev.error, pred.radius, ev.onset,
                             *(ev.probabilities if ev.probabilities is not None else [np.nan]*2)))
            if i < 3:
                continue
            proposal = track.paths()
            if proposal is None:
                continue
            truth = observed_path(t, xy, i)
            if truth is None:
                continue
            straight = xy[i]+MINUTES[:, None]*track.velocity
            mapped = proposal.channel is not None
            exits = mapped and outside(settings.grid, xy[i], (truth-xy[i])[None])[0] > 0
            base = score(straight[None], np.ones(1), truth)
            free = score(proposal.free, proposal.weights, truth)
            channel = score(proposal.channel, proposal.weights, truth) if mapped else free
            paths.append((proposal.method == 'mppi', mapped, exits, proposal.released,
                          *base, *free, *channel, *(free if proposal.released else channel)))
            if proposal.released and example is None:
                example = dict(time=t[i], timeline=timeline)
    return np.asarray(fixes).reshape(-1, 9), np.asarray(paths).reshape(-1, 12), example


def report(settings, segments, f, p):
    lines = [f'New York, 2023-02-10 | {len(segments)} segments',
             f'Scales [slow, moving] x [small, large]: {settings.scales.round(4).tolist()}',
             f'MPPI [1, 2-4, 5+]: {settings.allow[1:].tolist()}',
             f'Matched {int(f[:,5].astype(bool).sum())}, detector updates {int(f[:,6].sum())}, '
             f'onsets {int(f[:,7].sum())}, along {int(f[:,8].sum())}',
             'Group N raw_m corrected_m coverage_pct mean_radius_m loss_m']
    for label, rows in [('all', f), ('slow', f[f[:,0]==0]), ('moving', f[f[:,0]==1]),
                        ('previous-large', f[f[:,1]==1])]:
        if len(rows):
            raw, error, radius = rows[:,2:5].T
            loss = quantile_loss(radius-error)
            lines.append(f'{label} {len(rows)} {raw.mean():.3f} {error.mean():.3f} '
                         f'{100*(error<=radius).mean():.2f} {radius.mean():.3f} {loss.mean():.3f}')
    lines.append(f'Released exits {int(p[:,2] @ p[:,3])}, '
                 f'released with lower free energy {int(p[p[:,6]<p[:,8],3].sum())}')
    lines.append('Group N | mean energy / endpoint (m): straight, free, channel, release rule')
    for k, label in enumerate(['all','mppi','mapped','exit','released']):
        rows = p if not k else p[p[:,k-1]==1]
        values = rows[:,4:].mean(axis=0).reshape(-1,2) if len(rows) else []
        lines.append(f'{label} {len(rows)} ' + ' '.join(f'{a:.3f}/{b:.3f}' for a,b in values))
    return '\n'.join(lines)+'\n'


if __name__ == '__main__':
    settings = fit()
    segments = archive_tracks(10, 2)['New York']
    fixes, paths, example = replay(settings, segments)
    summary = report(settings, segments, fixes, paths)
    print(summary)
    Path('docs/engine-results.txt').write_text(summary)
    np.savez('output/engine.npz', fixes=fixes, paths=paths, **(example or {}))
