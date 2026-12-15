"""Separate motion startup, detector history and threshold choice on quiet vessels."""
import csv
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from delivery import START, WINDOW, vessel_fits
from development import calibrate, onsets, paths, vessel_errors
from recovery import QUIET

AGES = tuple(range(START, 91, 12))
SHARDS = 8
BATCH = 500


def histories(split, shard):
    rng = np.random.default_rng([split, shard])
    assert QUIET % (BATCH*SHARDS) == 0
    for _ in range(QUIET//(BATCH*SHARDS)):
        yield rng.normal(0, 5, (1, AGES[-1]+WINDOW, BATCH))


def window(score, age):
    # Two fixes initialize motion. Include the last pre-window detector state.
    return score[age-3:age+WINDOW-2].T


def calibration(shard):
    panels = []
    for i, y in enumerate(histories(13000, shard)):
        score = paths(vessel_errors(y)[0])
        # One window per episode for each fit. Balance ages within each shard.
        ages = (np.arange(BATCH)+i*BATCH) % len(AGES)
        mixed = np.empty((BATCH, WINDOW+1))
        for j, age in enumerate(AGES):
            mixed[ages == j] = window(score, age)[ages == j]
        panels.append(np.stack((mixed, window(score, AGES[-1]))))
    print('calibration', shard, flush=True)
    return np.concatenate(panels, axis=1)


def contrasts(y):
    z = vessel_errors(y)[0]
    full = paths(z)
    for age in AGES:
        start = age-START
        stop = age+WINDOW
        complete = window(full, age)
        if not start:
            yield complete, complete, complete
            continue
        recent = paths(z[start:stop-2])
        restart = paths(vessel_errors(y[:, start:stop])[0])
        yield complete, window(recent, START), window(restart, START)


def verify(shard, cuts):
    totals = np.zeros((len(AGES), 3, len(cuts), 4), dtype=np.int64)
    for y in histories(13001, shard):
        for t, scores in enumerate(contrasts(y)):
            counts = np.stack([onsets(x[None], cuts[:, None, None]).sum(axis=2)
                               for x in scores])
            # Paired increments telescope from both restarted to full history.
            delta = counts - counts[[1, 2, 2]]
            totals[t] += np.stack([a.sum(axis=2) for a in
                                   (counts, counts**2, delta, delta**2)], axis=-1)
    print('verification', shard, flush=True)
    return totals


def margin(total, second):
    """Normal 95% half-width from independent episode totals."""
    return 1.96*60*np.sqrt((second-total**2/QUIET)/(QUIET*(QUIET-1)))


def report(data, cuts):
    labels = [f'original_{i+1}' for i in range(len(cuts)-2)] + ['mixed', 'late']
    for t, age in enumerate(AGES):
        for j, mode in enumerate(('full', 'short', 'restart')):
            for i, cut in enumerate(cuts):
                count, squares, diff, dsq = data[t, j, i]
                fit = labels[i]
                rate = count*60/QUIET
                w = margin(count, squares)
                paired = []
                if j < 2:
                    d = diff*60/QUIET
                    dw = margin(diff, dsq)
                    paired = [('short', 'restart')[j], d, d-dw, d+dw]
                yield [age, mode, fit, cut, QUIET, count, rate, rate-w, rate+w,
                       int(.09 <= rate <= .11), *(paired or ['']*4)]


if __name__ == '__main__':
    with ProcessPoolExecutor(max_workers=SHARDS) as pool:
        panels = np.concatenate(list(pool.map(calibration, range(SHARDS))), axis=1)
        new = [calibrate(x, 4000) for x in panels]
        assert all(onsets(x, cut).sum() == 4000 for x, cut in zip(panels, new))
        del panels
        cuts = np.r_[vessel_fits(0.)[1][:, 0], new]
        print('cuts', cuts, flush=True)
        data = sum(pool.map(verify, range(SHARDS), [cuts]*SHARDS))
    with open('docs/stability.csv', 'w', newline='') as out:
        writer = csv.writer(out, lineterminator='\n')
        writer.writerow('age mode fit threshold episodes onsets rate lo hi passed reference difference diff_lo diff_hi'.split())
        writer.writerows(report(data, cuts))
