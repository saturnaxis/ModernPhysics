"""Compare revised compact target control with the exact original physics."""
import hashlib,json,re,subprocess,unittest
from pathlib import Path
from test_rutherford_detector_interactive import ROOT,CAND as BASE
CAND=ROOT/'Design/candidates/rutherford-detector-v1.3.07.03.01'
HTML=CAND/'rutherford-detector-interactive.html'

def model(path):
    return re.search(r'<script id="model">(.*?)</script>',path.read_text(),re.S).group(1)
class Toggle(unittest.TestCase):
    def test_scope_and_model(self):
        html=HTML.read_text()
        self.assertEqual(model(HTML),model(BASE/HTML.name))
        self.assertEqual((CAND/'proposed-F05-tabs.md').read_bytes(),(BASE/'proposed-F05-tabs.md').read_bytes())
        self.assertNotIn('<select',html)
        self.assertLess(html.index('id="target"'),html.index('id="angle"'))
        self.assertEqual(re.findall(r'<span>(Au|Pt|Ag)</span>',html),['Au','Pt','Ag'])
        self.assertEqual(html.count('name="target"'),3)
        self.assertEqual(html.count('aria-label="Gold (Au)"'),1)
        reg=json.loads((ROOT/'Design/CHAPTER04_RUTHERFORD_DETECTOR_TOGGLE_CANDIDATE.json').read_text())
        for f,h in reg['sha256'].items():self.assertEqual(hashlib.sha256((ROOT/f).read_bytes()).hexdigest(),h,f)
        self.assertEqual(hashlib.sha256((ROOT/'Chapter_4/structure-of-the-atom.ipynb').read_bytes()).hexdigest(),reg['original_notebook_sha256'])
        self.assertFalse((ROOT/'_static/rutherford-detector-interactive.html').exists())
    def test_ui_fixture(self):
        scripts=re.findall(r'<script[^>]*>(.*?)</script>',HTML.read_text(),re.S)
        fixture=r"""
const nodes=new Map();
function element(id){if(!nodes.has(id)){
 const n={id,clientWidth:660,style:{setProperty(){}},attrs:{},value:{angle:60,energy:5,thickness:60}[id]||'',textContent:'',innerHTML:'',_checked:id==='target-Au',getBoundingClientRect(){return {height:510}},setAttribute(k,v){this.attrs[k]=v},addEventListener(k,f){this[k]=f}};
 Object.defineProperty(n,'checked',{get(){return this._checked},set(v){this._checked=v;if(v&&id.startsWith('target-'))for(const [k,o] of nodes)if(k!==id&&k.startsWith('target-'))o._checked=false}});
 nodes.set(id,n)}return nodes.get(id)}
const document={getElementById:element,querySelector:element},window={frameElement:null,addEventListener(){}};
const getComputedStyle=()=>({gridTemplateColumns:'660px 169px'});class ResizeObserver{constructor(cb){}observe(){}}
"""
        checks=r"""
const E=id=>element(id),assert=(ok,m)=>{if(!ok)throw Error(m)};
assert(selectedTarget()==='Au'&&E('count').textContent===fmt(detector(60,5,'Au',60).count),'initial Au');
const original=E('plot').innerHTML;
for(const m of ['Pt','Ag','Au']){
 E('target-'+m).checked=true;E('target-'+m).change();
 assert(selectedTarget()===m&&E('count').textContent===fmt(detector(60,5,m,60).count),'target change');
}
assert(E('plot').innerHTML===original,'deterministic Au curve');
E('target-Ag').checked=true;E('target-Ag').change();
E('angle').value=175;E('angle').input();
assert(E('count').textContent===fmt(detector(175,5,'Ag',60).count),'angle state');
E('reset').click();
assert(selectedTarget()==='Au'&&E('angle').value===60&&E('plot').innerHTML===original,'reset');
console.log('toggle state fixture passed');
"""
        self.assertIn('toggle state fixture passed',subprocess.check_output(['node','-e',fixture+'\n'+'\n'.join(scripts)+'\n'+checks],text=True))
if __name__=='__main__':unittest.main()
