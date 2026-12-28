"""Fixed-center, nonrelativistic repulsive Coulomb scattering in SI units.

Incoming velocity is +x; signed impact parameter is the incoming y asymptote.
Trajectory parameter u increases with time, with u=0 at closest approach.
"""
from dataclasses import dataclass
import math
import numpy as np
from scipy.constants import elementary_charge, epsilon_0


@dataclass(frozen=True)
class Rutherford:
    mass: float
    energy: float
    coupling: float

    def __post_init__(self):
        if not all(math.isfinite(x) and x > 0 for x in (self.mass, self.energy, self.coupling)):
            raise ValueError('mass, energy and repulsive coupling must be finite and positive')

    @classmethod
    def from_charges(cls, mass, energy, z1, z2):
        return cls(mass, energy, z1*z2*elementary_charge**2/(4*math.pi*epsilon_0))

    @property
    def a(self):
        return self.coupling/(2*self.energy)

    @property
    def speed(self):
        return math.sqrt(2*self.energy/self.mass)

    def angle(self, b):
        """Unsigned deflection in radians, including the head-on limit."""
        return 2*math.atan2(self.a, abs(b))

    def closest(self, b):
        return self.a + math.hypot(self.a, b)

    def state(self, b, u):
        """Return (position, velocity, time), with final axis of arrays x,y.

        Hyperbolic anomaly u is dimensionless; time is measured from periapsis.
        The head-on case is the continuous radial limit, not a collision.
        """
        if not math.isfinite(b):
            raise ValueError('impact parameter must be finite')
        u = np.asarray(u, dtype=float)
        if not np.all(np.isfinite(u)):
            raise ValueError('anomaly must be finite')
        a, v = self.a, self.speed
        d = math.hypot(a, b)
        # Periapsis basis and direction of motion there.
        p = np.array([-a/d, b/d])
        q = np.array([b/d, a/d])
        ch, sh = np.cosh(u), np.sinh(u)
        r = a + d*ch
        pos = (d+a*ch)[..., None]*p + (b*sh)[..., None]*q
        vel = (a*sh[..., None]*p + b*ch[..., None]*q)* (v/r)[..., None]
        t = (a*u+d*sh)/v
        return pos, vel, t
