"""Exercise the actual active notebook solver without importing Manim."""
import ast, json, sys
from pathlib import Path
import numpy as np
from scipy.constants import h,c,e,m_e,epsilon_0
from scipy.integrate import solve_ivp
ROOT=Path(__file__).resolve().parents[2]
n=json.loads((ROOT/'Manim/Experimental_Quantum_manim.ipynb').read_text())
old=json.loads((ROOT/'Manim/provenance/Experimental_Quantum_manim_original.ipynb').read_text())
assert len(n['cells'])==len(old['cells'])
assert all(a==b for i,(a,b) in enumerate(zip(n['cells'],old['cells'])) if i!=29)
s=''.join(n['cells'][29]['source'])
assert s==(ROOT/'Manim/revisions/XRayBremsstrahlung_single_cell.txt').read_text()
tree=ast.parse(s.split('\n',1)[1])
constants={'Z_W','SOFTENING_M','DELAY_S','SCALE','TIME_SCALE','KEV','VOLTAGE_KV','FINAL_KEV','SCATTERING_IMPACT_PARAMETER_M'}
funcs={'potential','kinetic','momentum','rhs','total_energy','integrate'}
ns=dict(np=np,h=h,c=c,e=e,m_e=m_e,epsilon_0=epsilon_0,solve_ivp=solve_ivp)
for node in tree.body:
    if isinstance(node,ast.Assign) and isinstance(node.targets[0],ast.Name) and node.targets[0].id in constants or isinstance(node,ast.FunctionDef) and node.name in funcs:
        exec(compile(ast.Module(body=[node],type_ignores=[]),'<active scene>','exec'),ns)
import test_bremsstrahlung as tests
tests.integrate=ns['integrate']; tests.total_energy=ns['total_energy']; tests.audit()
print('PASS: active single-cell source and unchanged other notebook cells')
