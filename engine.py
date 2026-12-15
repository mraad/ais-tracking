"""Sequential AIS forecasts in a single local east/north coordinate frame."""

from dataclasses import dataclass

import numpy as np

from adaptive import moving, route_offset
from channels import channel_plans
from february import error_scales, previous_groups
from model import Detector
from paths import MINUTES, corrected, library, path_controls, supported_branches
from policy import eligible, experimental_release, reliable, route_scores
from tracking import Motion, components


@dataclass
class Settings:
    """Share one region's fitted parameters across independent tracks."""
    matches: np.ndarray
    history: tuple
    scales: np.ndarray
    controls: np.ndarray
    allow: np.ndarray
    grid: np.ndarray | None = None

    @classmethod
    def fit(cls, history_days, recent_days, grid=None):
        if len(history_days) != 5 or len(recent_days) != 3:
            raise ValueError('Supply five library days and three completed calibration days')
        for day in [*history_days, *recent_days]:
            if day.ndim != 2 or not len(day) or day.shape[1] < 10 or not np.isfinite(day[:, :10]).all():
                raise ValueError('Expected nonempty daily forecast tables with ten finite columns')
            if np.any(day[:, 6] <= 0) or np.any((np.diff(day[:, 1]) == 0) & (np.diff(day[:, 0]) <= 0)):
                raise ValueError('Require positive deviations and increasing times per segment')
        train = np.vstack(history_days[:2])
        history = library(history_days)
        controls = path_controls()
        allow = reliable([route_scores(history, day, controls) for day in recent_days])
        errors = np.concatenate([corrected(train, day) for day in recent_days])
        keys = np.vstack([previous_groups(day) for day in recent_days])
        scales = error_scales(keys, errors)
        return cls(train[moving(train)], history, scales, controls, allow, grid)


@dataclass
class Forecast:
    raw: np.ndarray
    center: np.ndarray
    sd: float
    radius: float
    matches: int


@dataclass
class Evidence:
    error: float
    z: np.ndarray
    probabilities: np.ndarray | None
    onset: bool
    direction: str | None
    forecast: Forecast | None = None


@dataclass
class Paths:
    free: np.ndarray
    channel: np.ndarray | None
    weights: np.ndarray
    support: int
    method: str
    released: bool = False


def _interval(last, time):
    dt = time - last
    if not np.isfinite(dt) or not 0 < dt <= 300:
        raise ValueError('Require increasing seconds within 300 s. Restart after a gap.')
    return dt


def _point(xy):
    point = np.asarray(xy, dtype=float)
    if point.shape != (2,) or not np.isfinite(point).all():
        raise ValueError('Expected a finite east/north pair')
    return point.copy()


class Tracker:
    """One associated track. All times are seconds and all points are meters."""

    def __init__(self, settings, t0, first, t1, second):
        dt = _interval(t0, t1)
        first, second = _point(first), _point(second)
        if np.linalg.norm(second-first) > 20*dt:
            raise ValueError('Initialization exceeds 20 m/s')
        self.settings = settings
        self.state = Motion(first, second, dt, 5, .002)
        self.time, self.point, self.dt = t1, second, dt
        self.velocity = (second-first)/dt
        self.large = False
        self._reset_alerts()

    def _reset_alerts(self):
        self.detectors = Detector(), Detector()
        self.run = 0
        self.high = False

    def forecast(self, time):
        """Predict at a requested time without consuming a measurement."""
        dt = _interval(self.time, time)
        return self._forecast(self.state.prior(dt))

    def _forecast(self, prediction):
        raw, sd, _ = prediction
        motion = int(np.linalg.norm(self.velocity) >= 1)
        offset, count = (route_offset(self.settings.matches, raw, self.velocity)
                         if motion else (np.zeros(2), 0))
        radius = sd * self.settings.scales[motion, int(self.large)]
        return Forecast(raw, raw+sd*offset, sd, radius, count)

    def observe(self, time, xy):
        """Score the prior, then assimilate one fix. Reject invalid transitions."""
        dt = _interval(self.time, time)
        point = _point(xy)
        if np.linalg.norm(point-self.point) > 20*dt:
            raise ValueError('Transition exceeds 20 m/s. Start a separate segment.')
        prediction = self.state.prior(dt)
        prior = self._forecast(prediction)
        z = (point-prior.raw)/prior.sd
        probabilities, onset, direction = None, False, None
        if max(dt, self.dt) <= 120 and np.linalg.norm(self.velocity) >= 1:
            axes = components(self.velocity[None], z[None])[0]
            probabilities = np.array([det.update(value)[2] for det, value in zip(self.detectors, axes)])
            high = bool(probabilities.max() >= .5)
            onset = self.run >= 3 and high and not self.high
            if onset:
                direction = 'along' if abs(axes[0]) >= abs(axes[1]) else 'across'
            self.run += 1
            self.high = high
        else:
            self._reset_alerts()
        self.state.assimilate(prediction, point)
        self.large = bool(np.linalg.norm(z) >= 2)
        self.velocity = (point-self.point)/dt
        self.point, self.time, self.dt = point, time, dt
        return Evidence(np.linalg.norm(point-prior.center), z, probabilities, onset, direction, prior)

    def can_predict_path(self):
        return self.dt <= 120 and np.linalg.norm(self.velocity) >= 1

    def paths(self):
        """Return five absolute positions per branch, before any later observations."""
        config = self.settings
        v, p = self.velocity, self.point
        if not self.can_predict_path():
            return None
        match = supported_branches(config.history, p, v)
        count = match[2] if match else 0
        if not eligible(count, config.allow):
            return Paths((p+MINUTES[:, None]*v)[None], None, np.ones(1), count, 'straight')
        routes, weights, _ = match
        free, biased = channel_plans(config.grid, p, v, routes, config.controls)
        channel = None if biased is None else p+biased
        released = experimental_release(channel is not None, self.run, self.high)
        return Paths(p+free, channel, weights, count, 'mppi', released)
