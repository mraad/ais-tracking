"""Development-only paired detector and calibration study on synthetic streams."""
import csv
from pathlib import Path
from time import perf_counter

import numpy as np

from model import DEFAULT_HAZARD, path_parameters
from motion_trial import START, WINDOW, scene
from tracking import Motion

METHODS = 'ABCDEF'
EVENTS = ('isolated', 'coordinated', 'fault')
# Six updates per window. Exposure in vessel-hours or county-months.
DESIGN = {'vessel': (12000, 1/60, .10), 'county': (2000, 6, .01)}
REPEATS = 20
PANEL = 2000


def errors(domain, noise, case):
    """Return stream x time x episode standardized errors."""
    if case not in ('quiet', *EVENTS) or domain not in DESIGN:
        raise ValueError('Unknown domain or scenario')
    if domain == 'county':
        z = noise.copy()
        if case != 'quiet':
            end = 1 if case == 'isolated' else len(z)
            stop = -WINDOW+1 if case == 'fault' else None
            z[:end, -WINDOW:stop] += 1.5
        return z
    # Fixed north component in metres. The east axis has independent updates.
    cases = dict(zip(('quiet', *EVENTS), ('steady', 'turn', 'group_turn', 'shared_bias')))
    _, xy = scene(np.zeros((5, START+WINDOW, 2)), cases[case])
    y = xy[:, :, 1, None] + 5*noise
    return vessel_errors(y)


def vessel_errors(y):
    """Standardize north positions in metres, sampled every ten seconds."""
    state = Motion(y[:, 0], y[:, 1], 10, 5, .002)
    z = np.empty_like(y[:, 2:])
    for t in range(2, y.shape[1]):
        prediction, sd = state.update(10, y[:, t])
        z[:, t-2] = (y[:, t]-prediction)/sd
    return z


def paths(z, correlations=(-.5, 0, .5), hazards=None):
    """Batch equivalent of Detector.update for bounded synthetic inputs."""
    rho = np.array(correlations)[:, None, None]
    loading, noise = path_parameters(rho)
    z = np.asarray(z, dtype=float)
    steps, n = z.shape
    weights = np.empty((len(rho), steps, n))
    means = np.empty_like(weights)
    variance = np.empty((len(rho), steps, 1))
    result = np.zeros_like(z)
    # Segment starts stay in chronological order. The first is never a break.
    for t, value in enumerate(z):
        if t:
            h = DEFAULT_HAZARD if hazards is None else hazards[t]
            var = variance[:, :t]
            mean = means[:, :t]
            pred_var = noise + loading**2 * var
            error = value - rho*z[t-1] - loading*mean
            weights[:, :t] *= (1-h)*np.exp(-.5*error**2/pred_var)/np.sqrt(pred_var)
            mean += var*loading/pred_var*error
            var *= noise/pred_var
            weights[:, t] = h*np.exp(-.25*value**2)/(np.sqrt(2)*len(rho))
        else:
            weights[:, t] = 1/len(rho)
        means[:, t] = value/2
        variance[:, t] = .5
        weights[:, :t+1] /= weights[:, :t+1].sum(axis=(0, 1))
        result[t] = weights[:, max(1,t-2):t+1].sum(axis=(0, 1))
    return result


def scores(z, scale):
    target = z[0]
    c = paths(target)
    p = DEFAULT_HAZARD
    previous = np.mean([paths(peer)[:-1] for peer in z[1:]], axis=0)
    hazard = np.full_like(target, p)
    hazard[1:] = 1/(1+(1-p)/p*np.exp(-2*(previous-(1-(1-p)**3))))
    e = paths((target-z[1:].mean(axis=0))/scale)
    return np.stack((abs(target), paths(target, (0,)), c, paths(target, hazards=hazard),
                     e, np.maximum(c, e)))[:, -WINDOW-1:].transpose(0, 2, 1)


def onsets(x, threshold):
    high = x > threshold
    return ~high[..., :-1] & high[..., 1:]


def calibrate(x, limit):
    """Count threshold crossings by sweeping the endpoints of rising intervals."""
    candidates = np.unique(x[x >= np.quantile(x, .9)])
    low, high = x[:, :-1], x[:, 1:]
    rising = high > low
    counts = (np.searchsorted(np.sort(low[rising]), candidates, side='right')
              - np.searchsorted(np.sort(high[rising]), candidates, side='right'))
    best = counts[counts <= limit].max()
    return candidates[counts == best][-1]


def sample(domain, rng, n):
    streams, steps = (5, START) if domain == 'vessel' else (7, 36)
    return rng.normal(size=(streams, steps+WINDOW, n))


def study(domain, writer):
    n, exposure, budget = DESIGN[domain]
    train, panel, *splits = [np.random.default_rng(s) for s in
                             np.random.SeedSequence([30127, list(DESIGN).index(domain)]).spawn(2+2*REPEATS)]
    z = errors(domain, sample(domain, train, PANEL), 'quiet')
    scale = (z[0]-z[1:].mean(axis=0)).std()
    noise = sample(domain, panel, PANEL)
    events = [scores(errors(domain, noise, case), scale) for case in EVENTS]

    def quiet(rng):
        return np.concatenate([scores(errors(domain, sample(domain, rng, min(500, n-start)), 'quiet'), scale)
                               for start in range(0, n, 500)], axis=1)

    for i in range(REPEATS):
        start = perf_counter()
        calibration = quiet(splits[2*i])
        verification = quiet(splits[2*i+1])
        decisions = []
        for j, method in enumerate(METHODS):
            threshold = calibrate(calibration[j], int(n*exposure*budget))
            rates = [onsets(x[j], threshold).sum()/(n*exposure) for x in (calibration, verification)]
            hits = np.array([onsets(x[j], threshold).any(axis=1) for x in events])
            decisions.append((method, threshold, rates, hits))
        reference = decisions[METHODS.index('C')][-1]
        for method, threshold, rates, hits in decisions:
            writer.writerow([domain, i+1, method, scale, threshold, *rates, *hits.sum(axis=1),
                             *(hits & ~reference).sum(axis=1), *(reference & ~hits).sum(axis=1)])
        print(domain, i+1, round(perf_counter()-start, 2), flush=True)


if __name__ == '__main__':
    with Path('docs/development.csv').open('w', newline='') as out:
        writer = csv.writer(out, lineterminator='\n')
        writer.writerow(['domain', 'repeat', 'method', 'scale', 'threshold', 'calibration_rate',
                         'verification_rate', *EVENTS, *['added_'+e for e in EVENTS],
                         *['removed_'+e for e in EVENTS]])
        for domain in DESIGN:
            study(domain, writer)
