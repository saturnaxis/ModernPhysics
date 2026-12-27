"""Converged illustrative fixed-nucleus scattering model (not a quantum emission model).

SI state [x, y, px, py], scaled for adaptive integration. Fixed physical emission
delay preserves the intended 20 * 1e-21 s offset in the original scene.
"""
import numpy as np
from scipy.constants import c, e, m_e, epsilon_0
from scipy.integrate import solve_ivp

Z_W = 74.0
SOFTENING_M = 2e-14
DELAY_S = 2e-20
SCALE = np.array([1e-11, 1e-11, m_e*c, m_e*c])
TIME_SCALE = 1e-18
KEV = 1e3*e

def potential(r):
    return -Z_W*e**2/(4*np.pi*epsilon_0*np.hypot(r, SOFTENING_M))

def kinetic(p):
    u2 = np.sum(np.asarray(p)**2, axis=0)/(m_e*c)**2
    return m_e*c*c*u2/(np.sqrt(1+u2)+1)

def momentum(K):
    return np.sqrt(K*(K+2*m_e*c*c))/c

def rhs(t, state):
    x,y,px,py = state
    gamma = np.sqrt(1+(px*px+py*py)/(m_e*c)**2)
    coeff = -Z_W*e**2/(4*np.pi*epsilon_0*(x*x+y*y+SOFTENING_M**2)**1.5)
    return np.array([px/(gamma*m_e),py/(gamma*m_e),coeff*x,coeff*y])

def total_energy(state):
    return kinetic(state[2:])+potential(np.hypot(state[0],state[1]))

def integrate(rtol=1e-9, atol=1e-11, max_step=1e-21):
    def scaled_rhs(t, z):
        return rhs(t*TIME_SCALE, z*SCALE)*TIME_SCALE/SCALE
    def closest(t,z):
        return np.dot(z[:2],z[2:])
    closest.direction = 1
    def exit_event(t,z):
        return z[0]-6
    exit_event.direction = 1
    exit_event.terminal = True
    initial = np.array([-6e-11,8.5e-12,momentum(35*KEV-potential(np.hypot(6e-11,8.5e-12))),0.])
    opts = dict(rtol=rtol, atol=atol, max_step=max_step/TIME_SCALE, dense_output=True, method='DOP853')
    first = solve_ivp(scaled_rhs,(0,1.8),initial/SCALE,events=closest,**opts)
    if not first.success or len(first.t_events[0]) != 1:
        raise RuntimeError('Expected a single closest-approach event')
    t_closest = first.t_events[0][0]
    t_emit = t_closest + DELAY_S/TIME_SCALE
    if t_emit >= first.t[-1]: raise RuntimeError('Emission outside incoming trajectory')
    before = first.sol(t_emit)*SCALE
    after = before.copy()
    after[2:] *= momentum(23*KEV-potential(np.hypot(*before[:2])))/np.linalg.norm(before[2:])
    second = solve_ivp(scaled_rhs,(t_emit,3),after/SCALE,events=exit_event,**opts)
    if not second.success or len(second.t_events[0]) != 1:
        raise RuntimeError('Outgoing electron did not reach exit')
    # Common physical sampling eliminates adaptive-grid dependence from comparisons and rendering.
    t_in = np.linspace(0,t_emit,1000)
    t_out = np.linspace(t_emit,second.t_events[0][0],1000)
    incoming = first.sol(t_in)*SCALE[:,None]
    outgoing = second.sol(t_out)*SCALE[:,None]
    return dict(incoming=incoming,outgoing=outgoing,before=before,after=after,
                closest_s=t_closest*TIME_SCALE,emit_s=t_emit*TIME_SCALE,exit_s=t_out[-1]*TIME_SCALE)
