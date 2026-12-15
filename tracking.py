"""Motion experiment on associated 2D coordinates in metres or pixels."""

import numpy as np

from model import Detector

R95 = np.sqrt(-2 * np.log(.05))


def components(velocity, errors):
    """Rotate standardized errors into prior course and left-normal axes."""
    unit = velocity / np.linalg.norm(velocity, axis=1)[:, None]
    along = np.sum(errors * unit, axis=1)
    cross = unit[:, 0]*errors[:, 1] - unit[:, 1]*errors[:, 0]
    return np.column_stack((along, cross))


class Motion:
    """Constant-velocity state shared by offline and sequential forecasts."""

    def __init__(self, first, second, dt, sigma, q):
        if not (np.isfinite(sigma) and sigma > 0 and np.isfinite(q) and q >= 0):
            raise ValueError("Expected positive sigma and nonnegative q")
        self.r, self.q = sigma**2, q
        self.position = second.copy()
        self.velocity = (second - first) / dt
        # The second measurement contributes to both position and velocity.
        self.cov = self.r, self.r/dt, 2*self.r/dt**2 + q*dt/3

    def prior(self, dt):
        p, c, v = self.cov
        p += 2*dt*c + dt**2*v + self.q*dt**3/3
        c += dt*v + self.q*dt**2/2
        v += self.q*dt
        return self.position + self.velocity*dt, np.sqrt(p+self.r), (p, c, v)

    def update(self, dt, point):
        return self.assimilate(self.prior(dt), point)

    def assimilate(self, prior, point):
        prediction, sd, (p, c, v) = prior
        error = point - prediction
        self.position = prediction + p/(p+self.r)*error
        self.velocity += c/(p+self.r)*error
        self.cov = p*self.r/(p+self.r), c*self.r/(p+self.r), v-c**2/(p+self.r)
        return prediction, sd


def innovations(times, xy, sigma, q):
    """Return one-step position forecasts, per-axis SDs and standardized errors.

    sigma is the position noise SD. q is white acceleration spectral density.
    Both axes share the covariance because the noise is isotropic.
    """
    times, xy = np.asarray(times, float), np.asarray(xy, float)
    if (times.ndim != 1 or len(times) < 3 or xy.shape != (len(times), 2)
            or not np.isfinite(times).all() or not np.isfinite(xy).all()
            or np.any(np.diff(times) <= 0)):
        raise ValueError("Need three or more finite positions with increasing times")
    state = Motion(xy[0], xy[1], times[1]-times[0], sigma, q)
    predictions = np.empty_like(xy[2:])
    sd = np.empty(len(predictions))
    for i, dt in enumerate(np.diff(times[1:])):
        predictions[i], sd[i] = state.update(dt, xy[i+2])
    return predictions, sd, (xy[2:] - predictions) / sd[:, None]


def breaks(z, correlations=(-0.5, 0, 0.5), *, times=None):
    """Recent-break probability over three reports, or 180 seconds with timestamps."""
    detector = Detector(correlations)
    if times is None:
        return np.array([detector.update(value)[2] for value in z])
    times = np.asarray(times, float)
    if (times.shape != (len(z),) or not np.isfinite(times).all() or np.any(np.diff(times) <= 0)):
        raise ValueError("Expected increasing times in seconds aligned with errors")
    first = np.searchsorted(times, times - 180, side="right")
    return np.array([detector.update(value, seconds=times[i]-times[i-1] if i else None,
                                     recent_count=i+1-first[i])[2] for i, value in enumerate(z)])
