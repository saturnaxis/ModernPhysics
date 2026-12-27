"""Offline numerical regression; requires SciPy but not the Manim renderer."""
import numpy as np
from bremsstrahlung_model import integrate,total_energy,KEV,DELAY_S

def audit():
    cases = [(1e-5,1e-7,4e-20),(1e-7,1e-9,2e-20),(1e-9,1e-11,1e-21),(1e-11,1e-13,5e-22)]
    runs = [integrate(*case) for case in cases]
    ref = runs[-1]
    for params, run in zip(cases,runs):
        ein = np.max(np.abs(total_energy(run['incoming'])/KEV-35))
        eout = np.max(np.abs(total_energy(run['outgoing'])/KEV-23))
        jump = (total_energy(run['before'])-total_energy(run['after']))/KEV
        error = max(np.max(np.linalg.norm((run[key]-ref[key])[:2],axis=0)) for key in ['incoming','outgoing'])
        angle = np.degrees(np.arctan2(*run['outgoing'][[3,2],-1]))
        print(f'{params}: errors keV {ein:.3e}, {eout:.3e}; jump {jump:.10f} keV; path difference {error:.3e} m; exit angle {angle:.8f} deg; closest {run["closest_s"]:.10e} s')
        limit = 1e-3 if params == cases[0] else 1e-5
        assert ein < limit and eout < limit
        assert abs(jump-12)<limit and error<1e-15
        assert np.isclose(run['emit_s']-run['closest_s'],DELAY_S,rtol=1e-12,atol=0)
        assert np.array_equal(run['before'][:2],run['after'][:2])
        assert np.isclose(run['outgoing'][0,-1],6e-11,rtol=1e-8,atol=0)
        assert np.dot(run['before'][2:],run['after'][2:])>0
        assert np.isclose(np.cross(np.r_[run['before'][2:],0],np.r_[run['after'][2:],0])[-1],0,atol=1e-60)
    errors = [max(np.max(np.linalg.norm((r[key]-ref[key])[:2],axis=0)) for key in ['incoming','outgoing']) for r in runs]
    assert errors[2] < errors[1] < errors[0]
    assert max(np.max(np.linalg.norm((runs[2][key]-ref[key])[:2],axis=0)) for key in ['incoming','outgoing'])<1e-17
    print('PASS: four-level convergence, conserved K+U on both legs, fixed event delay, prescribed energy jump and exit.')

if __name__ == '__main__':
    audit()
