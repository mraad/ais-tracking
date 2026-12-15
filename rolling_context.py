"""Matched continuous rolling decisions with four synchronized peers."""
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from correlation_trial import LEVELS
from rolling import MINUTES, SHARDS, START, WINDOW, calibrate, onsets, paths, quiet_report, vessel_errors, vessel_fits, write
from stability import BATCH, QUIET

SCALES = tuple(vessel_fits(r)[0] for r in LEVELS)
RULES = [('C', None)] + [(m, r) for r in LEVELS for m in ('F', 'G')]


def scores(noise, target_change=0., peer_change=0.):
    """Two independent north noise series in metres generate the target and peer mean."""
    target, other = vessel_errors(noise)
    target = target + target_change
    c = paths(target)[-1]
    out = [c]
    for rho, scale in zip(LEVELS, SCALES):
        # Conditional peer mean for four equicorrelated Gaussian peers.
        peer = rho*(target-target_change) + np.sqrt((1-rho)*(.25+rho))*other + peer_change
        f = np.maximum(c, paths((target-peer)/scale)[-1])
        supported = abs(target[-3:].sum(axis=0)) > abs(peer[-3:].sum(axis=0))
        out.extend((f, np.where(supported, f, c)))
    return np.stack(out)


def series(noise):
    return np.stack([scores(noise[:, end-START:end]) for end in range(START, noise.shape[1]+1)],
                    axis=-1)


def batches(split, shard, length):
    rng = np.random.default_rng([split, shard])
    assert QUIET % (BATCH*SHARDS) == 0
    for _ in range(QUIET//(BATCH*SHARDS)):
        yield rng.normal(0, 5, (2, length, BATCH))


def training(shard):
    x = np.concatenate([series(y) for y in batches(15000, shard, START+WINDOW)], axis=1)
    print('training', shard, flush=True)
    return x


def fit(parts):
    cuts = []
    for i, rule in enumerate(RULES):
        x = np.concatenate([part[i] for part in parts])
        cut = calibrate(x, 4000)
        assert onsets(x, cut).sum() == 4000
        print(rule, cut, flush=True)
        cuts.append(cut)
    return np.array(cuts)


def verify(shard, cuts):
    totals = np.zeros((len(RULES), len(MINUTES), 2), dtype=np.int64)
    for i, y in enumerate(batches(15001, shard, MINUTES[-1]+WINDOW)):
        up = onsets(series(y), cuts[:, None, None])
        counts = up.reshape(len(RULES), BATCH, len(MINUTES), WINDOW).sum(axis=-1)
        totals[:, :, 0] += counts.sum(axis=1)
        totals[:, :, 1] += (counts**2).sum(axis=1)
        if shard == 0 and (i+1) % 50 == 0:
            print('verification batches per worker', i+1, flush=True)
    print('verified', shard, flush=True)
    return totals


def report(totals, cuts):
    for (method, rho), data, cut in zip(RULES, totals, cuts, strict=True):
        rules = [(age, method, cut) for age in MINUTES]
        rows = list(quiet_report(rules, data))
        passed = int(all(r[-1] for r in rows))
        for row in rows:
            yield [rho, *row, passed]


if __name__ == '__main__':
    with ProcessPoolExecutor(max_workers=SHARDS) as pool:
        cuts = fit(list(pool.map(training, range(SHARDS))))
        totals = sum(pool.map(verify, range(SHARDS), [cuts]*SHARDS))
    write('rolling-context', 'rho age method threshold episodes onsets rate lo hi passed eligible',
          report(totals, cuts))
