"""Calibrate fixed-time position radii by heading and course at forecast time."""
import csv
from pathlib import Path

import numpy as np

from engine import Tracker
from forecast_data import observed_positions, quantile_loss, split_segments
from horizons import centers, scored_windows
from paths import MINUTES
from regions import BOXES
from replay_engine import fit
from study_data import load_february

GROUPS = ('aligned', 'divergent', 'missing')


def group(velocity, heading):
    """Use east/north velocity in m/s and reported degrees clockwise from north."""
    if not 0 <= heading < 360:
        return 2
    course = np.degrees(np.arctan2(*velocity))
    return int(abs((course - heading + 180) % 360 - 180) >= 5)


def samples(settings, data):
    for a in split_segments(data):
        for i, velocity, errors in scored_windows(settings, a[:, 0], observed_positions(a)):
            yield [group(velocity, a[i, 10]), *errors[1]]


def calibrate(rows):
    """Return pooled, heading availability and disagreement radii in meters."""
    keys, errors = rows[:, 0], rows[:, 1:]
    pooled = np.quantile(errors, .95, axis=0)

    def estimate(mask, fallback):
        return np.quantile(errors[mask], .95, axis=0) if mask.sum() >= 100 else fallback

    valid = estimate(keys != 2, pooled)
    missing = estimate(keys == 2, pooled)
    return np.array([[pooled]*3, [valid, valid, missing],
                     [estimate(keys == 0, valid), estimate(keys == 1, valid), missing]])


def terminal(settings, data, radii):
    """Forecast from the last two fixes in each segment, without a future report."""
    for segment, a in enumerate(split_segments(data)):
        if len(a) < 2:
            continue
        t0, t1 = a[-2:, 0]
        first, second = observed_positions(a[-2:])
        track = Tracker(settings, t0, first, t1, second)
        points = centers(track.paths())
        if points is None:
            continue
        key = group(track.velocity, a[-1, 10])
        for lead, point, radius in zip(MINUTES, points, radii[key], strict=True):
            yield segment, int(t1), lead, *point, GROUPS[key], radius


def evaluate(name):
    settings = fit(name)
    days = [np.array(list(samples(settings, load_february(name, d)))) for d in range(11, 17)]
    past = np.vstack(days[:3])
    radii = calibrate(past)
    test = np.vstack(days[3:])
    lines = [name, 'Group calibration_n test_n radius_m_at_60_120_180_240_300s']
    for k, label in enumerate(GROUPS):
        values = ' '.join(f'{x:.2f}' for x in radii[2, k])
        lines.append(f'{label} {(past[:,0]==k).sum()} {(test[:,0]==k).sum()} {values}')
    lines.append('Sample lead_s N | coverage_pct/radius_m/loss_m pooled availability disagreement')
    for label, rows in [('All', test), *zip(('14', '15', '16'), days[3:])]:
        radius = radii[:, rows[:, 0].astype(int)]
        diff = radius - rows[:, 1:]
        stats = np.stack([100*(diff >= 0).mean(axis=1), radius.mean(axis=1),
                          quantile_loss(diff).mean(axis=1)], axis=-1)
        for i, lead in enumerate(MINUTES):
            if label == 'All' or lead == 300:
                scores = ' '.join(f'{c:.2f}/{r:.2f}/{l:.3f}' for c,r,l in stats[:, i])
                lines.append(f'{label} {lead} {len(rows)} | {scores}')
    forecasts = list(terminal(settings, load_february(name, 16), radii[2]))
    return '\n'.join(lines), forecasts


if __name__ == '__main__':
    reports, forecasts = [], []
    for name in [*BOXES, 'Miami']:
        report, rows = evaluate(name)
        reports.append(report)
        forecasts.extend((name, *row) for row in rows)
        print(report, flush=True)
    Path('docs/direction-radius.txt').write_text('\n\n'.join(reports)+'\n')
    with Path('output/direction-radius.csv').open('w', newline='') as out:
        writer = csv.writer(out)
        writer.writerow(['region', 'segment', 'start_second', 'lead_s', 'east_m', 'north_m',
                         'heading_group', 'radius95_m'])
        writer.writerows(forecasts)
