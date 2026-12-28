"""Independent numerical checks of the Chapter 4 donor model."""
import math
import numpy as np
from scipy.constants import physical_constants, elementary_charge
from scipy.integrate import solve_ivp
from rutherford_model import Rutherford

m = physical_constants['alpha particle mass'][0]
model = Rutherford.from_charges(m, 5e6*elementary_charge, 2, 79)
a, v = model.a, model.speed
assert math.isclose(model.closest(0), 2*a)
assert model.angle(0) == math.pi
assert math.isclose(model.angle(a), math.pi/2)
assert model.angle(1e8*a) < 3e-8
assert math.isclose(model.closest(1e8*a)/(1e8*a), 1, rel_tol=2e-8)
for B in (0, .01, .1, 1, 3, 10, 100, -.1, -1, -10):
    b = B*a
    u = np.linspace(-5, 5, 401)
    p, w, t = model.state(b, u)
    r = np.linalg.norm(p, axis=1)
    np.testing.assert_allclose(.5*m*np.sum(w*w, axis=1)+model.coupling/r, model.energy, rtol=2e-13)
    np.testing.assert_allclose((p[:,0]*w[:,1]-p[:,1]*w[:,0])/(a*v), -B, atol=2e-12)
    assert math.isclose(r[200], model.closest(b), rel_tol=1e-14)
    assert np.all(np.diff(t)>0)
    # Integrate Newton's equation independently in scaled units.
    def rhs(_, y):
        xy = y[:2]
        return np.r_[y[2:], xy/np.linalg.norm(xy)**3]
    s = t*v/a
    y0 = np.r_[p[0]/a, w[0]/v]
    sol = solve_ivp(rhs, (s[0], s[-1]), y0, t_eval=s, rtol=2e-11, atol=2e-12)
    assert sol.success
    np.testing.assert_allclose(sol.y.T, np.c_[p/a,w/v], rtol=2e-6, atol=2e-6)
    _, far, _ = model.state(b, np.array([-22.,22.]))
    np.testing.assert_allclose(far[0]/v, [1,0], atol=1e-8)
    theta = model.angle(b)
    np.testing.assert_allclose(far[1]/v, [math.cos(theta), math.copysign(math.sin(theta), b)], atol=1e-8)
    mirror, _, _ = model.state(-b,u)
    np.testing.assert_allclose(mirror/a, p/a*[1,-1], atol=1e-12)
for args in ((0,1,1),(1,-1,1),(1,1,0),(1,1,float('nan'))):
    try: Rutherford(*args)
    except ValueError: pass
    else: raise AssertionError('invalid model accepted')
print('Rutherford: 10 signed trajectories, independent ODE, conservation, asymptotes, symmetry and limits passed')
