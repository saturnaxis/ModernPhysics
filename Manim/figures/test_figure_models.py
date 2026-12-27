"""Scientific checks for the three authorized figures without writing images."""
import numpy as np
from spectral_and_crt import crt_path,spectra,BALMER
from zinc_stopping_potential import stopping_voltage,f0,h_over_e
from scipy.constants import physical_constants

x,y,tail,yt,slope = crt_path()
assert np.all(np.diff(y)>=0) and x[-1]==tail[0] and y[-1]==yt[0]
assert np.allclose(np.diff(yt)/np.diff(tail),slope,rtol=1e-12)
assert np.all(y<.94)
wave,lines,emission,absorption = spectra()
assert np.allclose(wave[lines.argmax(axis=0)],BALMER,atol=.05)
for line in BALMER:
    mask = np.abs(wave-line)<4
    assert abs(wave[mask][emission[mask].argmax()]-line)<.11
    assert abs(wave[mask][absorption[mask].argmin()]-line)<.11
R=physical_constants['Rydberg constant'][0]/(1+physical_constants['electron-proton mass ratio'][0])
vacuum_nm=1e9/(R*(1/4-1/np.array([6,5,4,3])**2))
assert np.allclose(BALMER,vacuum_nm/1.00028,atol=.12,rtol=0)
assert stopping_voltage(0)==-4.3 and abs(stopping_voltage(f0/1e14))<1e-12
assert np.isclose((stopping_voltage(14)-stopping_voltage(12))/2,h_over_e*1e14)
assert np.all(stopping_voltage(np.array([11,11.5,12.5,13.5,14.3]))>0)
print('PASS: Thomson tangent continuity and plate clearance; calibrated Balmer extrema; zinc threshold, intercept and slope.')
