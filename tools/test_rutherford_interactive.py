from pathlib import Path
import json, subprocess, re
import numpy as np
from scipy.constants import elementary_charge
from rutherford_model import Rutherford
root=Path(__file__).resolve().parents[1]
html=(root/'Design/candidates/rutherford/rutherford-interactive.html').read_text()
js=re.search(r'<script id="model">(.*?)</script>',html,re.S).group(1)
cases=[[b,k,u] for b in [-100,-40,0,1,40,100] for k in [3,5,10] for u in [-4,-1,0,1,4]]
actual=json.loads(subprocess.check_output(['node','-e',js+'\nconsole.log(JSON.stringify('+json.dumps(cases)+'.map(c=>model(...c))))']))
for (b,k,u),q in zip(cases,actual):
    m=Rutherford.from_charges(1,k*1e6*elementary_charge,2,79)
    p,_,_=m.state(b*1e-15,u)
    np.testing.assert_allclose([q['x'],q['y'],q['rmin'],q['theta']], [* (p/1e-15),m.closest(b*1e-15)/1e-15,m.angle(b*1e-15)],rtol=2e-7,atol=1e-7)
print(f'{len(cases)} JavaScript/Python cases passed')
