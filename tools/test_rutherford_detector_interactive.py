"""Cross-check Rutherford annular-detector model against SI and integration."""
import hashlib,json,math,re,subprocess,unittest
from pathlib import Path
from scipy.constants import elementary_charge,epsilon_0,Avogadro
from scipy.integrate import quad
from rutherford_model import Rutherford
from scipy.constants import physical_constants

ROOT=Path(__file__).resolve().parents[1]
CAND=ROOT/'Design/candidates/rutherford-detector-v1.3.07.03'
HTML=CAND/'rutherford-detector-interactive.html'
MODEL=re.search(r'<script id="model">(.*?)</script>',HTML.read_text(),re.S).group(1)
def js(body):
    return json.loads(subprocess.check_output(['node','-e',MODEL+'\n'+body],text=True))

class Detector(unittest.TestCase):
    def test_physics_reference(self):
        cases=js('''let results=[];for(const target of ['Au','Pt','Ag'])for(const K of [4,5,7])for(const t of [20,60,100])for(const a of [25,60,90,135,175])results.push([target,K,t,a,detector(a,K,target,t)]);console.log(JSON.stringify(results))''')
        mats={'Au':(79,19320,.19696657),'Pt':(78,21450,.195084),'Ag':(47,10500,.1078682)}
        for target,K,t,a,d in cases:
            Z,rho,M=mats[target]
            n=rho*Avogadro/M
            m=Rutherford.from_charges(physical_constants['alpha particle mass'][0],K*1e6*elementary_charge,2,Z)
            lo,hi=math.radians(a-5),math.radians(a+5)
            # Independent differential cross section integrated with solid-angle weighting.
            sigma=quad(lambda angle: (m.a**2/(4*math.sin(angle/2)**4))*2*math.pi*math.sin(angle),lo,hi,epsabs=1e-40)[0]
            omega=2*math.pi*(math.cos(lo)-math.cos(hi))
            area=.1**2*omega*1e4
            cumulative=n*t*1e-9*math.pi*(m.a/math.tan(math.radians(a)/2))**2
            for k,v in {'n':n,'sigma':sigma,'omega':omega,'area':area,'fraction':n*t*1e-9*sigma,'count':1e7*n*t*1e-9*sigma,'density':1e7*n*t*1e-9*sigma/area,'cumulative':cumulative}.items():
                self.assertAlmostEqual(d[k]/v,1,places=7,msg=k)
            self.assertAlmostEqual(m.angle(m.a/math.tan(lo/2)),lo,places=12)
            self.assertAlmostEqual(m.angle(m.a/math.tan(hi/2)),hi,places=12)
    def test_ratios_and_support(self):
        result=js('''const q=(a,K,m,t)=>detector(a,K,m,t).count;let lo=Infinity,hi=0,p=0;for(const m of Object.keys(MATERIALS))for(let K=4;K<=7;K+=.5)for(let t=20;t<=100;t+=10)for(let a=25;a<=175;a+=.5){let d=detector(a,K,m,t);lo=Math.min(lo,d.count);hi=Math.max(hi,d.count);p=Math.max(p,d.fraction,d.cumulative)}console.log(JSON.stringify([q(60,4,'Au',60)/q(60,7,'Au',60),q(60,5,'Au',100)/q(60,5,'Au',20),q(60,5,'Pt',60)/q(60,5,'Ag',60),lo,hi,p,q(25,5,'Au',60)/q(175,5,'Au',60),impact(180,5,'Au')]))''')
        e,t,m,lo,hi,p,angular,b180=result
        self.assertAlmostEqual(e,(7/4)**2);self.assertAlmostEqual(t,5)
        self.assertAlmostEqual(m,(21450/.195084*78**2)/(10500/.1078682*47**2))
        self.assertGreater(lo,.01);self.assertLess(hi,1e4);self.assertLess(p,.001)
        self.assertGreater(angular,100);self.assertEqual(b180,0)
        invalid=js('''let fails=0;for(const x of [[0,5,'Au',60],[176,5,'Au',60],[60,3,'Au',60],[60,5,'bad',60],[60,5,'Au',320],[NaN,5,'Au',60]])try{detector(...x)}catch{fails++}console.log(JSON.stringify(fails))''')
        self.assertEqual(invalid,6)
    def test_ui_fixture(self):
        scripts=re.findall(r'<script[^>]*>(.*?)</script>',HTML.read_text(),re.S)
        fixture=r"""
const nodes=new Map();
function element(id){if(!nodes.has(id)){nodes.set(id,{id,clientWidth:660,style:{setProperty(){}},attrs:{},value:{angle:60,energy:5,target:'Au',thickness:60}[id]||'',textContent:'',innerHTML:'',getBoundingClientRect(){return {height:510}},setAttribute(k,v){this.attrs[k]=v},addEventListener(k,f){this[k]=f}})}return nodes.get(id)}
const document={getElementById:element,querySelector:element},window={frameElement:null,addEventListener(){}};
const getComputedStyle=()=>({gridTemplateColumns:'660px 169px'});class ResizeObserver{constructor(cb){}observe(){}}
"""
        checks=r"""
const E=id=>element(id),assert=(x,m)=>{if(!x)throw Error(m)};
assert(E('count').textContent===fmt(detector(60,5,'Au',60).count),'initial state');
assert(E('interval').textContent==='55°–65°','bin width');
const before=E('plot').innerHTML;
E('angle').value=175;E('angle').input();assert(E('interval').textContent==='170°–180°','backscatter edge');
assert(E('count').textContent===fmt(detector(175,5,'Au',60).count),'angle count');
assert(E('plot').innerHTML!==before&&E('detector').innerHTML.includes('170°–180°'),'selected geometry');
E('target').value='Ag';E('target').change();assert(E('count').textContent===fmt(detector(175,5,'Ag',60).count),'target response');
E('energy').value=7;E('energy').input();E('thickness').value=100;E('thickness').input();
assert(E('density').textContent===fmt(detector(175,7,'Ag',100).density),'density response');
E('reset').click();assert(E('angle').value===60&&E('target').value==='Au'&&E('energy').value===5&&E('thickness').value===60,'reset');
assert(E('plot').innerHTML===before,'deterministic reset');
console.log('UI fixture passed');
"""
        self.assertIn('UI fixture passed',subprocess.check_output(['node','-e',fixture+'\n'+'\n'.join(scripts)+'\n'+checks],text=True))
    def test_candidate_only(self):
        reg=json.loads((ROOT/'Design/CHAPTER04_RUTHERFORD_DETECTOR_CANDIDATE.json').read_text())
        for f,h in reg['sha256'].items():self.assertEqual(hashlib.sha256((ROOT/f).read_bytes()).hexdigest(),h,f)
        self.assertEqual(hashlib.sha256((ROOT/'Chapter_4/structure-of-the-atom.ipynb').read_bytes()).hexdigest(),reg['original_notebook_sha256'])
        self.assertFalse((ROOT/'_static/rutherford-detector-interactive.html').exists())
        s=''.join(json.loads((ROOT/'Chapter_4/structure-of-the-atom.ipynb').read_text())['cells'][5]['source'])
        orig=re.search(r'^\x60{3}\{figure\} F05-differential-scattering.svg\n:name: fraction-scattered-fig\n:alt: ([^\n]+)\n:class: custom-wide-figure\n\n(.+?)\n\x60{3}$',s,re.M|re.S)
        proposal=(CAND/'proposed-F05-tabs.md').read_text()
        self.assertIn(orig.group(1),proposal);self.assertIn(orig.group(2),proposal)
        self.assertIn(':name: fraction-scattered-fig',proposal)
        self.assertLess(proposal.index('{tab-item} Figure'),proposal.index('{tab-item} Interactive'))
if __name__=='__main__':unittest.main()
