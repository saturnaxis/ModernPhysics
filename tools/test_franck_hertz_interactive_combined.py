"""Verify exact unchanged model and the simplified dual-axis candidate."""
import hashlib,json,re,subprocess,unittest
from rutherford_detector_history import historical_path, original_notebook
from generate_franck_hertz_interactive_combined import ROOT,CAND,generate
from generate_franck_hertz_interactive import CAND as ORIGINAL
HTML=CAND/'franck-hertz-interactive.html'
def model(html):
    return re.search(r'<script id="model">(.*?)</script>',html,re.S).group(1)
class Combined(unittest.TestCase):
    def test_model_and_generation(self):
        self.assertEqual(HTML.read_text(),generate())
        self.assertEqual(model(HTML.read_text()),model((ORIGINAL/HTML.name).read_text()))
        self.assertEqual((CAND/'proposed-F11-tabs.md').read_bytes(),(ORIGINAL/'proposed-F11-tabs.md').read_bytes())
    def test_scope_and_protections(self):
        reg=json.loads((ROOT/'Design/CHAPTER04_FH_INTERACTIVE_COMBINED_CANDIDATE.json').read_text())
        for f,h in reg['sha256'].items(): self.assertEqual(hashlib.sha256(historical_path(f).read_bytes()).hexdigest(),h,f)
        self.assertEqual(hashlib.sha256(original_notebook()).hexdigest(),reg['original_notebook_sha256'])
        self.assertFalse((ROOT/'_static/franck-hertz-interactive.html').exists())
        html=HTML.read_text()
        self.assertEqual(len(re.findall(r'<svg id="plot"',html)),1)
        self.assertEqual(len(re.findall(r'<input ',html)),2)
        self.assertEqual(len(re.findall(r'<button ',html)),2)
        self.assertNotIn('id="sweep"',html)
    def test_dual_axes_and_ui(self):
        scripts=re.findall(r'<script[^>]*>(.*?)</script>',HTML.read_text(),re.S)
        fixture=r"""
const nodes=new Map();
function element(id){if(!nodes.has(id)){nodes.set(id,{id,clientWidth:660,style:{setProperty(){}},attrs:{},value:id==='voltage'?10:id==='retarding'?1.5:'',textContent:'',innerHTML:'',getBoundingClientRect(){return {height:460}},setAttribute(k,v){this.attrs[k]=v},addEventListener(k,f){this[k]=f}})}return nodes.get(id)}
const document={getElementById:element,querySelector:element},window={frameElement:null,addEventListener(){}};
const getComputedStyle=()=>({gridTemplateColumns:'660px 169px'});
class ResizeObserver{constructor(cb){} observe(){}}
let callback;const requestAnimationFrame=f=>{callback=f;return 1},cancelAnimationFrame=()=>{};
"""
        checks=r"""
const E=id=>element(id),assert=(x,m)=>{if(!x)throw Error(m)},almost=(a,b)=>Math.abs(a-b)<1e-7;
assert(E('energy').textContent==='0.20 eV'&&E('energyLabel').textContent==='Grid energy','initial energy');
assert(E('events').textContent===2&&E('outcome').textContent==='Rejected','initial state');
const markup=E('plot').innerHTML;
assert(markup.includes('Historical current (arb. units)')&&markup.includes('Model collection (%)'),'labeled independent axes');
const markers=[...markup.matchAll(/<circle cx="([^"]+)" cy="([^"]+)" r="4" class="historical-point"/g)];
assert(markers.length===29,'all historical markers');
const l=59,R=598,top=40,bottom=228,X=u=>l+(R-l)*u/15;
for(let i=0;i<29;i++){
 assert(almost(+markers[i][1],X(HISTORICAL[i][0])),'historical x');
 assert(almost(+markers[i][2],bottom-(bottom-top)*HISTORICAL[i][1]/350),'historical current axis');
}
const curve=markup.match(/id="modelCurve" points="([^"]+)"/)[1];
for(const point of curve.split(' ')){
 const [x,y]=point.split(',').map(Number),v=(x-l)*15/(R-l);
 assert(almost(y,bottom-(bottom-top)*collection(Math.min(15,Math.max(0,v)),1.5)),'model fraction axis')
}
E('retarding').value=3;E('retarding').input();
const changed=E('plot').innerHTML;
assert(changed.match(/id="modelCurve" points="([^"]+)"/)[1]!==curve,'model responds to retarding voltage');
assert(JSON.stringify([...changed.matchAll(/<circle cx="([^"]+)" cy="([^"]+)" r="4" class="historical-point"/g)])===JSON.stringify(markers),'historical markers unchanged');
E('voltage').value=4;E('retarding').value=1.5;E('voltage').input();
assert(E('outcome').textContent==='Collected'&&E('fraction').textContent==='100.0%','subthreshold');
E('play').click();assert(E('energyLabel').textContent==='Kinetic energy'&&E('outcome').textContent==='In transit','play');
callback(100);callback(200);E('play').click();assert(E('play').textContent==='Play electron','pause');
E('reset').click();assert(E('voltage').value===10&&E('retarding').value===1.5,'reset');
assert(E('outcome').textContent==='Rejected'&&E('events').textContent===2,'reset outcome');
console.log('combined axes and UI fixture passed');
"""
        self.assertIn('combined axes and UI fixture passed',subprocess.check_output(['node','-e',fixture+'\n'+'\n'.join(scripts)+'\n'+checks],text=True))
if __name__=='__main__':unittest.main()
