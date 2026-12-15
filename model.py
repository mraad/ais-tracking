"""Online Gaussian change-point detector for standardized motion errors."""
from math import expm1, isfinite, log, log1p, pi

import numpy as np

DEFAULT_HAZARD = 1 / 36


def path_parameters(rho):
    """Return mean loading and noise variance for unit marginal variance."""
    rho = np.asarray(rho, dtype=float)
    if not np.all(np.abs(rho) < 1):
        raise ValueError("Each correlation must be strictly between -1 and 1")
    return 1 - rho, 1 - rho**2


def log_density(error, variance):
    return -0.5 * (np.log(2 * pi * variance) + error**2 / variance)


class Detector:
    """One row per possible segment start and one column per correlation."""

    def __init__(self, correlations=(-0.5, 0, 0.5), hazard=DEFAULT_HAZARD):
        self.rho = np.array(correlations, dtype=float, copy=True)
        if self.rho.ndim != 1 or not self.rho.size or not 0 < hazard < 1:
            raise ValueError("Supply correlations and a hazard between zero and one")
        self.loading, self.noise = path_parameters(self.rho)
        self.hazard = hazard
        self.previous = 0.0
        self.log_weights = np.empty((0, self.rho.size))
        self.mean = self.log_weights.copy()
        self.var = self.log_weights.copy()

    def _predictive_parameters(self):
        predicted = self.rho * self.previous + self.loading * self.mean
        variance = self.noise + self.loading**2 * self.var
        return predicted, variance

    def update(self, z, *, seconds=None, recent_count=3):
        """Return prior predictive mean, log density and recent-break posterior."""
        if not isfinite(z):
            raise ValueError("Expected a finite innovation")
        hazard = self.hazard
        if seconds is not None:
            if not isfinite(seconds) or seconds <= 0:
                raise ValueError("Expected a positive interval in seconds")
            hazard = -expm1(log1p(-self.hazard) * seconds / 60)
        if recent_count < 1:
            raise ValueError("Recent window must contain the current update")
        h = hazard if len(self.mean) else 1.0
        predicted, variance = self._predictive_parameters()
        forecast = (1 - h) * np.sum(np.exp(self.log_weights) * predicted)
        error = z - predicted
        growth = self.log_weights + (log(1 - hazard) if hazard < 1 else -np.inf) + log_density(error, variance)
        # At a break draw a fresh mean from N(0,1) and a uniform correlation.
        reset = log(h / self.rho.size) + log_density(z, 2.0)
        joint = np.vstack((np.full(self.rho.size, reset), growth))
        score = np.logaddexp.reduce(joint.ravel())
        self.log_weights = joint - score
        gain = self.var * self.loading / variance
        self.mean = np.vstack((np.full(self.rho.size, z / 2), self.mean + gain * error))
        self.var = np.vstack((np.full(self.rho.size, 0.5), self.var * self.noise / variance))
        self.previous = z
        # The oldest row is the initial segment, never evidence of a break.
        recent = np.exp(self.log_weights[:-1][:recent_count]).sum()
        return float(forecast), float(score), min(float(recent), 1.0)
