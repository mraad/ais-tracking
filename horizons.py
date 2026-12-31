"""Forecast New York Harbor positions at fixed times from the last two fixes."""
import csv
from dataclasses import replace
from pathlib import Path

import numpy as np

from engine import Tracker
from forecast_data import observed_positions, split_segments
from harbor import unproject
from paths import MINUTES, library, observed_path
from policy import reliable, route_scores
from replay_engine import fit
from study_data import load_february


def centers(proposal):
    """Return the mean of the channel branches with the tracker's normal fallbacks."""
    if proposal is None:
        return None
    paths = proposal.channel if proposal.channel is not None else proposal.free
    return np.average(paths, axis=0, weights=proposal.weights)


def update_routes(settings, name='New York'):
    """Use routes from February 1-10. Select the support groups on February 11-13."""
    history = library([load_february(name, day) for day in range(1, 11)])
    scores = [route_scores(history, load_february(name, day), settings.controls) for day in range(11, 14)]
    return replace(settings, history=history, allow=reliable(scores))


def segments(day):
    data = load_february('New York', day)
    for a in split_segments(data):
        yield a[:, 0], observed_positions(a)


def scored_windows(settings, t, xy):
    for i in range(1, len(t)):
        if t[i] + MINUTES[-1] > t[-1]:
            break
        track = Tracker(settings, t[i-1], xy[i-1], t[i], xy[i])
        if not track.can_predict_path():
            continue
        truth = observed_path(t, xy, i)
        if truth is None:
            continue
        prediction = centers(track.paths())
        straight = xy[i] + MINUTES[:,None]*track.velocity
        yield i, track.velocity, np.linalg.norm(np.stack([straight, prediction])-truth, axis=2)


def errors(settings, tracks):
    rows = [distances for t, xy in tracks
            for _, _, distances in scored_windows(settings, t, xy)]
    if not rows:
        raise ValueError('No complete moving windows')
    return np.array(rows)


def export(settings, tracks, radius, path):
    count = 0
    with path.open('w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['segment','start_second','lead_s','east_m','north_m','radius95_m',
                         'longitude','latitude','method','support'])
        for segment, (t, xy) in enumerate(tracks):
            if len(t) < 2:
                continue
            proposal = Tracker(settings, t[-2], xy[-2], t[-1], xy[-1]).paths()
            forecast = centers(proposal)
            if forecast is None:
                continue
            count += 1
            for lead, point, r in zip(MINUTES, forecast, radius, strict=True):
                lon, lat = unproject(point)
                method = 'channel' if proposal.channel is not None else proposal.method
                writer.writerow([segment, int(t[-1]), lead, *point, r, lon, lat, method, proposal.support])
    return count


def main():
    settings = update_routes(fit())
    past = np.vstack([errors(settings, segments(d)) for d in range(11,14)])
    radius = np.quantile(past[:,1], .95, axis=0)
    test = np.vstack([errors(settings, segments(d)) for d in range(14,17)])
    count = export(settings, segments(16), radius, Path('output/ais-forecasts.csv'))
    lines = [f'New York | February 2023 | calibration {len(past)} | test {len(test)} | terminal forecasts {count}',
             'lead_s straight_mean_m model_mean_m radius95_m coverage_pct']
    for i, lead in enumerate(MINUTES):
        straight, model = test[:,:,i].T
        lines.append(f'{lead} {straight.mean():.2f} {model.mean():.2f} {radius[i]:.2f} '
                     f'{100*np.mean(model <= radius[i]):.2f}')
    text = '\n'.join(lines)+'\n'
    Path('docs/horizons.txt').write_text(text)
    print(text)


if __name__ == '__main__':
    main()
