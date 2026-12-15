"""Compare Miami direction estimates on common January 2009 forecast starts."""
import argparse
from pathlib import Path

import numpy as np

from engine import Settings, Tracker
from horizons import centers
from miami import daily_tracks
from paths import observed_path
from policy import load_miami_2009


def clean_legs(t, xy, status):
    """Index each incoming leg by its end fix. Time in seconds, east/north in m."""
    dt = np.diff(t)
    distance = np.linalg.norm(np.diff(xy, axis=0), axis=1)
    ok = ((status[:-1] == 0) & (status[1:] == 0) & (dt >= 50) & (dt <= 70)
          & (distance >= 15) & (distance <= 500) & (distance >= dt) & (distance <= 20*dt))
    return np.r_[False, ok]


def direction(current, previous, filtered=None, heading=np.nan):
    """Average unit vectors and retain the most recent speed in m/s."""
    speed = np.linalg.norm(current)
    total = current/speed + previous/np.linalg.norm(previous)
    if filtered is not None and np.linalg.norm(filtered) >= 1:
        total += filtered/np.linalg.norm(filtered)
    if 0 <= heading < 360:
        angle = np.deg2rad(heading)
        total += [np.sin(angle), np.cos(angle)]
    length = np.linalg.norm(total)
    return current if length < 1e-10 else total * (speed/length)


def replay(settings, extra, t, xy):
    heading = extra[:, 1]
    clean = clean_legs(t, xy, extra[:, 2])
    velocity = np.diff(xy, axis=0) / np.diff(t)[:, None]
    tracks = [None]*4
    run = 0
    starts = np.zeros(len(t), bool)
    alerts = np.zeros((len(t), 4), bool)
    fixes, endpoints, delays = [], [], []
    for i in range(1, len(t)):
        events = [track.observe(t[i], xy[i]) if track else None for track in tracks]
        if i == 1:
            tracks[0] = Tracker(settings, t[0], xy[0], t[1], xy[1])
        # Score even if the arriving fix ends the clean run.
        if starts[i-1]:
            fixes.append([(e.error, e.error <= e.forecast.radius, e.forecast.radius) for e in events])
        if not clean[i]:
            tracks[1:] = [None]*3
            run = 0
            continue
        run += 1
        if run == 1:
            tracks[1:] = [Tracker(settings, t[i-1], xy[i-1], t[i], xy[i]) for _ in range(3)]
            continue
        v, prev = velocity[i-1], velocity[i-2]
        tracks[2].velocity = direction(v, prev)
        tracks[3].velocity = direction(v, prev, tracks[3].state.velocity, heading[i])
        if run < 5:
            continue
        starts[i] = True
        alerts[i] = [e.onset for e in events]
        truth = observed_path(t, xy, i)
        if truth is not None:
            course = np.degrees(np.arctan2(*v))
            gap = abs((course - heading[i] + 180) % 360 - 180) if 0 <= heading[i] < 360 else np.nan
            errors = [np.linalg.norm(centers(track.paths())[-1] - truth[-1]) for track in tracks]
            endpoints.append([*errors, gap])

    valid = (heading >= 0) & (heading < 360)
    change = np.abs((np.diff(heading) + 180) % 360 - 180)
    for i in range(2, len(t)-2):
        if (starts[i:i+3].all() and valid[i-2:i+1].all() and change[i-2] < 5 <= change[i-1]):
            dt = t[i:i+3] - t[i]
            delays.append(np.where(alerts[i:i+3], dt[:, None], np.inf).min(axis=0))
    return fixes, endpoints, alerts[starts], delays


def report(results):
    fixes, endpoints, alerts, delays = [np.concatenate([a for a in group if len(a)])
                                        for group in zip(*results)]
    lines = ['Miami | January 2009 | history 1-5 | calibration 6-8 | test 9-11',
             f'Next reports {len(fixes)} | endpoints {len(endpoints)} | alert checks {len(alerts)} | heading events {len(delays)}',
             'Method next_m end300_m coverage_pct radius_m alerts alert_pct hits hit_pct mean_delay_s']
    for i, method in enumerate(['A_baseline', 'B_clean', 'C_course', 'D_combined']):
        error, covered, radius = fixes[:, i].mean(axis=0)
        hit = np.isfinite(delays[:, i])
        delay = delays[hit, i].mean() if hit.any() else np.nan
        lines.append(f'{method} {error:.3f} {endpoints[:, i].mean():.3f} {100*covered:.2f} '
                     f'{radius:.2f} {alerts[:, i].sum()} {100*alerts[:, i].mean():.2f} '
                     f'{hit.sum()} {100*hit.mean():.2f} {delay:.1f}')
    gap = endpoints[:, 4]
    lines.append('Start heading-course difference | N | mean endpoint error m A B C D')
    for label, mask in [('Below 5 deg', gap < 5), ('At least 5 deg', gap >= 5),
                        ('Missing heading', np.isnan(gap))]:
        if mask.any():
            means = endpoints[mask, :4].mean(axis=0)
            lines.append(f'{label} | {mask.sum()} | ' + ' '.join(f'{x:.3f}' for x in means))
    return '\n'.join(lines) + '\n'


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('geodatabase', type=Path)
    args = parser.parse_args()
    days = [load_miami_2009(d) for d in range(1, 9)]
    settings = Settings.fit(days[:5], days[5:])
    results, daily = [], []
    for day, segments in enumerate(daily_tracks(args.geodatabase, status=True), 1):
        if 9 <= day <= 11:
            rows = [replay(settings, *segment) for segment in segments]
            results.extend(rows)
            daily.append(f'Day {day}\n' + report(rows).split('\n', 1)[1])
    text = report(results) + "\n" + "\n".join(daily)
    print(text, end='')
    Path('docs/direction.txt').write_text(text)
