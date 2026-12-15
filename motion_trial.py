"""Paired trials on synthetic vessel positions. No external data required."""
import numpy as np

from tracking import breaks, innovations

CASES = ("steady", "turn", "jump", "shared_bias", "group_turn", "gap", "hidden_turn")
METHODS = ("absolute_z", "independent", "path", "relative_path")
START = 30
WINDOW = 6


def scene(noise, case):
    """One target and four reference vessels with the same report times."""
    if case not in CASES:
        raise ValueError(case)
    t = np.arange(noise.shape[1]) * 10.0
    xy = noise.copy()
    xy[:, :, 0] += 4 * t
    xy[:, :, 1] += np.arange(len(xy))[:, None] * 100
    if case in ("turn", "group_turn", "hidden_turn"):
        # A heading change at constant speed. The first changed report is START.
        dt = np.maximum(0, t - t[START - 1])
        heading = np.deg2rad(12)
        displacement = 4 * dt[:, None] * np.array([np.cos(heading)-1, np.sin(heading)])
        xy[:len(xy) if case == "group_turn" else 1] += displacement
    if case == "jump":
        xy[0, START, 1] += 20
    if case == "shared_bias":
        xy[:, START:, 1] += 20
    if case in ("gap", "hidden_turn"):
        keep = (t < t[START]) | (t >= t[START + 4])
        return t[keep], xy[:, keep]
    return t, xy


def scores(times, xy):
    # The initial course is east. North is the fixed cross-track axis.
    z = np.array([innovations(times, track, sigma=5, q=0.002)[2][:, 1] for track in xy])
    peers = z[1:]
    relative = (z[0] - peers.mean(axis=0)) / np.sqrt(1 + 1 / len(peers))
    return np.column_stack((abs(z[0]), breaks(z[0], (0,)), breaks(z[0]), breaks(relative)))


def simulate(seed, count, cases):
    rng = np.random.default_rng(seed)
    results = np.empty((count, len(cases), WINDOW, len(METHODS)))
    for trial in range(count):
        noise = rng.normal(0, 5, (5, START + WINDOW + 4, 2))
        for j, case in enumerate(cases):
            times, xy = scene(noise, case)
            first = START - 2
            results[trial, j] = scores(times, xy)[first:first + WINDOW]
    return results


if __name__ == "__main__":
    calibration = simulate(501, 500, ("steady",))[:, 0]
    thresholds = np.quantile(calibration.max(axis=1), 0.95, axis=0)
    trials = simulate(502, 500, CASES)
    print("Methods", *METHODS)
    print("Thresholds", thresholds.round(4))
    print("Fraction with at least one alert in six received reports")
    for case, hits in zip(CASES, (trials > thresholds).any(axis=2).mean(axis=0)):
        print(case, *(f"{x:.3f}" for x in hits))
