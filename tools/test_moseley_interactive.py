"""Exact historical observations, independent physics and JS state regression."""
import csv
import hashlib
import json
import math
import re
import subprocess
import unittest
from pathlib import Path
from generate_moseley_interactive import ROOT,CAND,HTML,DATA,generate

MODEL=re.search(r'<script id="model">(.*?)</script>',HTML.read_text(),re.S).group(1)
UI=re.search(r'<script id="ui">(.*?)</script>',HTML.read_text(),re.S).group(1)
def js(body):
    return json.loads(subprocess.check_output(['node','-e',MODEL+'\n'+body],text=True))

class MoseleyInteractive(unittest.TestCase):
    def test_exact_observations_and_selection(self):
        with DATA.open(newline='') as stream: data=list(csv.DictReader(stream))
        expected={}
        for row in data:
            for line in ('alpha','beta','phi','gamma'):
                lam=row[line+'_angstrom']
                if lam and (line!='alpha' or row['alpha_status']=='measured'):
                    expected[(row['series']+'-'+line,int(row['Z']))]=(row['element'],lam)
        rows,counts=js('console.log(JSON.stringify([OBSERVATIONS,SERIES.map(s=>visible(s).length)]))')
        self.assertEqual(len(rows),len(expected))
        self.assertEqual(counts,[21,13,23,19,6,10])
        self.assertEqual({(s,z):(el,lam) for s,z,el,lam in rows},expected)
        self.assertNotIn(('L-alpha',59),expected)
        self.assertEqual(expected['L-beta',59],('Pr','2.265'))
        for z in (43,61,75): self.assertNotIn(('L-alpha',z),expected)
        self.assertEqual(HTML.read_text(),generate())
    def test_conversion_and_geometry(self):
        results=js('console.log(JSON.stringify(OBSERVATIONS.map(r=>{const f=freq(r[3]);return [r,f,root(f),inverseX(xValue(f,"root"),"root"),inverseX(xValue(f,"frequency"),"frequency"),axes("root",700,420).x(f),axes("frequency",700,420).x(f),axes("root",700,420).y(r[1])]})))')
        for row,f,sqrt,back1,back2,x1,x2,y in results:
            z=row[1];want=299792458/(float(row[3])*1e-10)
            for actual in (f,back1,back2): self.assertAlmostEqual(actual/want,1,places=13)
            self.assertAlmostEqual(sqrt,math.sqrt(want)/1e8,places=12)
            self.assertAlmostEqual(x1,66+616*(math.sqrt(want)/1e8-4)/21,places=10)
            self.assertAlmostEqual(x2,66+616*(want/1e18)/6.5,places=10)
            self.assertAlmostEqual(y,19+345*(83-z)/73,places=10)
            self.assertTrue(66<=x1<=682 and 66<=x2<=682)
    def test_guides(self):
        result=js('console.log(JSON.stringify(SERIES.map(s=>[s,guidePoints(s)])))')
        for key,pts in result:
            if key not in ('K-alpha','L-alpha'):
                self.assertEqual(pts,[]);continue
            boundaries=(13,47) if key=='K-alpha' else (40,79)
            self.assertEqual((pts[0][0],pts[-1][0]),boundaries)
            self.assertEqual(len(pts),161)
            factor,screen=(.75,1) if key=='K-alpha' else (5/36,7.4)
            for z,f in pts:
                reference=299792458*10973731.568157*factor*(z-screen)**2
                self.assertAlmostEqual(f/reference,1,places=13)
            self.assertTrue(all(a[1]<b[1] for a,b in zip(pts,pts[1:])))
    def test_ui_fixture(self):
        fixture=r"""
const nodes=new Map();
function element(id){if(!nodes.has(id)){nodes.set(id,{id,clientWidth:700,style:{},attrs:{},value:id==='series'?'all':'',checked:['guides','scale-root'].includes(id),textContent:'',innerHTML:'',getBoundingClientRect(){return {height:id==='plot'?420:300}},setAttribute(k,v){this.attrs[k]=v},addEventListener(k,f){this[k]=f}})}return nodes.get(id)}
const document={getElementById:element,querySelector:element},window={frameElement:null,addEventListener(){}},matchMedia=()=>({matches:false});class ResizeObserver{constructor(cb){}observe(){}}
"""
        checks=r"""
const assert=(ok,msg)=>{if(!ok)throw Error(msg)},count=()=>[...plot.innerHTML.matchAll(/data-id="/g)].length,ng=()=>[...plot.innerHTML.matchAll(/data-guide="/g)].length;
assert(count()===92&&ng()===2,'initial all data');
const start=plot.innerHTML;
seriesEl.value='L-alpha';seriesEl.change();assert(count()===23&&ng()===1,'series filter');
const id=OBSERVATIONS.findIndex(r=>r[0]==='L-alpha'&&r[1]===79);
measurement.value=String(id);measurement.change();
assert(E('lambda').textContent==='1.287'&&E('z').textContent===79&&E('identity').textContent.includes('Au'),'actual reading');
const before=plot.innerHTML;E('scale-frequency').checked=true;E('scale-frequency').change();
assert(count()===23&&plot.innerHTML!==before&&plot.innerHTML.includes('10¹⁸ Hz')&&E('lambda').textContent==='1.287','axis transform');
guideEl.checked=false;guideEl.change();assert(ng()===0&&count()===23,'guides hide independently');
seriesEl.value='K-beta';seriesEl.change();assert(count()===13&&E('lambda').textContent==='—','excluded selection cleared');
selectPoint(id);assert(selected===null,'cannot select hidden data');
const clickId=visible('K-beta')[0].id;
plot.click({target:{closest:()=>({dataset:{id:String(clickId)}})}});
assert(selected===clickId&&E('identity').textContent.includes('Al'),'point click');
E('reset').click();assert(count()===92&&ng()===2&&plot.innerHTML===start&&measurement.value===''&&E('lambda').textContent==='—','reset');
console.log('fixture passed');
"""
        self.assertIn('fixture passed',subprocess.check_output(['node','-e',MODEL+'\n'+fixture+'\n'+UI+'\n'+checks],text=True))
    def test_candidate_only(self):
        reg=json.loads((ROOT/'Design/CHAPTER04_MOSELEY_INTERACTIVE_CANDIDATE.json').read_text())
        for file,h in reg['sha256'].items():
            self.assertEqual(hashlib.sha256((ROOT/file).read_bytes()).hexdigest(),h,file)
        notebook=ROOT/'Chapter_4/structure-of-the-atom.ipynb'
        self.assertEqual(hashlib.sha256(notebook.read_bytes()).hexdigest(),reg['original_notebook_sha256'])
        self.assertFalse((ROOT/'_static/moseley-interactive.html').exists())
        source=''.join(json.loads(notebook.read_text())['cells'][21]['source'])
        old=re.search(r'^\x60{3}\{figure\} F09-moseley-experimental.svg\n:name: moseley-experiment-fig\n:alt: ([^\n]+)\n:class: custom-wide-figure\n\n(.+?)\n\x60{3}$',source,re.M|re.S)
        proposal=(CAND/'proposed-F09-tabs.md').read_text()
        self.assertIn(old[1],proposal);self.assertIn(old[2],proposal)
        self.assertLess(proposal.index('{tab-item} Figure'),proposal.index('{tab-item} Interactive'))
        self.assertIn(':name: moseley-experiment-fig',proposal)

if __name__=='__main__': unittest.main()
