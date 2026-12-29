from rutherford_detector_history import historical_path, original_notebook
"""Compare the embedded JavaScript model with independent numerical references."""
import csv,hashlib,json,math,re,subprocess,unittest
from pathlib import Path
from generate_franck_hertz_interactive import ROOT,CAND,generate
HTML=CAND/'franck-hertz-interactive.html'
def javascript():
    return re.search(r'<script id="model">\s*(.*?)</script>',HTML.read_text(),re.S).group(1)
def run_js(body):
    return json.loads(subprocess.check_output(['node','-e',javascript()+'\n'+body],text=True))

class Candidate(unittest.TestCase):
    def test_generation_and_data(self):
        self.assertEqual(HTML.read_text(),generate())
        data=run_js('console.log(JSON.stringify(HISTORICAL))')
        with (ROOT/'tools/data/franck_hertz_curve3_pixels.csv').open() as f:
            expected=[[(float(row['x_px'])-5)*15/608,(710-float(row['y_px']))*350/701] for row in csv.DictReader(f)]
        self.assertEqual(data,expected);self.assertEqual(len(data),29)
        self.assertEqual(data[0],[0,0]);self.assertEqual(data[-1][0],15)
    def test_physics(self):
        cases=run_js('''let a=[];for(let v of [0,1,4.899,4.9,5,6.4,6.401,9.8,10,14.7,15])for(let r of [0,1.5,3]){let t=trace(v,r);a.push([t,Array.from({length:101},(_,i)=>stateAt(t,i/100))])}console.log(JSON.stringify(a))''')
        for t,states in cases:
            v,r=t['v'],t['r'];n=int(math.floor((v+1e-10)/4.9))
            self.assertEqual(len(t['collisions']),n)
            self.assertAlmostEqual(t['grid']+n*4.9,v,9)
            self.assertEqual(t['collected'],v>0 and t['grid']>r+1e-10)
            for i,x in enumerate(t['collisions'],1):self.assertAlmostEqual(v*x,i*4.9,9)
            for s in states:
                self.assertGreaterEqual(s['k'],0);self.assertLessEqual(s['x'],2)
                gain=v*min(s['x'],1);loss=4.9*s['count']+r*max(0,s['x']-1)
                self.assertAlmostEqual(gain-loss,s['k'],8)
            self.assertTrue(states[-1]['done'])
            if not t['collected']:self.assertAlmostEqual(states[-1]['k'],0,8)
        for a,b in [(4.9,9.8),(9.8,14.7)]:self.assertAlmostEqual(b-a,4.9)
    def test_collection_reference(self):
        cases=run_js('''let a=[];for(let v=0;v<=15;v+=.13)for(const r of [0,0.4,1.5,3])a.push([v,r,collection(v,r)]);console.log(JSON.stringify(a))''')
        # Independent midpoint quadrature of the initial kinetic-energy distribution.
        N=4000
        for v,r,result in cases:
            count=sum((v+.8*(i+.5)/N)%4.9>r for i in range(N))
            self.assertAlmostEqual(result,count/N,delta=2/N)
            self.assertGreaterEqual(result,0);self.assertLessEqual(result,1)
        for v,r,z in run_js('console.log(JSON.stringify([[3,1.5,collection(3,1.5)],[4,1.5,collection(4,1.5)],[4.9,1.5,collection(4.9,1.5)],[9.8,1.5,collection(9.8,1.5)]]))'):
            self.assertEqual(z,1 if v<4.9 else 0)
    def test_ui_state_with_dom_fixture(self):
        scripts=re.findall(r'<script[^>]*>(.*?)</script>',HTML.read_text(),re.S)
        fixture=r"""
const nodes=new Map();
function element(id){if(!nodes.has(id)){nodes.set(id,{id,clientWidth:660,style:{setProperty(){}},attrs:{},value:id==='voltage'?10:id==='retarding'?1.5:'',textContent:'',innerHTML:'',getBoundingClientRect(){return {height:550}},setAttribute(k,v){this.attrs[k]=v},addEventListener(k,f){this[k]=f}})}return nodes.get(id)}
const document={getElementById:element,querySelector:element},window={frameElement:null,addEventListener(){}};
const getComputedStyle=()=>({gridTemplateColumns:'700px 180px'});
class ResizeObserver{constructor(cb){} observe(){}}
let callback;const requestAnimationFrame=f=>{callback=f;return 1},cancelAnimationFrame=()=>{};
"""
        checks=r"""
const E=id=>element(id), assert=(x,m)=>{if(!x)throw Error(m)};
assert(E('outcome').textContent==='Rejected','initial outcome');
assert(E('gridEnergy').textContent==='0.20 eV','initial energy');
E('voltage').value=4;E('voltage').input();
assert(E('outcome').textContent==='Collected','subthreshold collection');
E('play').click();assert(E('outcome').textContent==='In transit','play');
callback(100);callback(200);E('play').click();assert(E('play').textContent==='Play electron','pause');
E('sweep').click();callback(100);callback(200);E('sweep').click();
assert(E('sweep').textContent==='Resume sweep','sweep pause');
E('reset').click();assert(E('voltage').value===10&&E('retarding').value===1.5,'reset values');
assert(E('outcome').textContent==='Rejected'&&E('events').textContent==='2 × 4.9 eV','reset outcome');
assert(E('plot').innerHTML.includes('Historical current')&&E('tube').innerHTML.includes('Hg*'),'rendered markup');
console.log('UI state fixture passed');
"""
        self.assertIn('UI state fixture passed',subprocess.check_output(['node','-e',fixture+'\n'+'\n'.join(scripts)+'\n'+checks],text=True))
    def test_candidate_only_and_hashes(self):
        reg=json.loads((ROOT/'Design/CHAPTER04_FH_INTERACTIVE_CANDIDATE.json').read_text())
        for file,digest in reg['sha256'].items():self.assertEqual(hashlib.sha256(historical_path(file).read_bytes()).hexdigest(),digest,file)
        self.assertEqual(hashlib.sha256(original_notebook()).hexdigest(),reg['original_notebook_sha256'])
        self.assertFalse((ROOT/'_static/franck-hertz-interactive.html').exists())
        s=''.join(json.loads((ROOT/'Chapter_4/structure-of-the-atom.ipynb').read_text())['cells'][23]['source'])
        original=re.search(r'^\x60{3}\{figure\} F11-franck-hertz-curve3.svg\n:name: FH-voltage-fig\n:alt: (.+)\n:class: custom-wide-figure\n\n(.+?)\n\x60{3}$',s,re.M|re.S)
        proposal=(CAND/'proposed-F11-tabs.md').read_text()
        self.assertIn(original.group(1),proposal);self.assertIn(original.group(2),proposal)
        self.assertLess(proposal.index('{tab-item} Figure'),proposal.index('{tab-item} Interactive'))
        self.assertIn(':name: FH-voltage-fig',proposal)
if __name__=='__main__':unittest.main()
