'use strict';
// Test the actual shipped model source, not a reimplementation.
const assert=require('node:assert/strict'), fs=require('node:fs'), vm=require('node:vm'), path=require('node:path');
const root=path.join(__dirname,'..');
const read=p=>fs.readFileSync(path.join(root,p),'utf8');
const close=(a,b,rtol=1e-8)=>assert.ok(Math.abs(a-b)<=rtol*Math.max(Math.abs(b),1e-30),`${a} != ${b}`);
const pe=read('_static/photoelectric-effect.html');
const model=pe.match(/<script id="photoelectric-model">([\s\S]*?)<\/script>/)[1];
const P=vm.runInNewContext(model+'\n({photoelectric,defaults,HC,H,C,E,AREA,QE})');
const calc=(o={})=>P.photoelectric({...P.defaults,...o});
assert.ok(calc().above);
close(calc().energy,4.9593679373);
close(calc().stop,calc().energy-4.3);
close(calc({phi:2.93,wavelength:400}).k,0.16960496083);
assert.equal(calc({wavelength:700}).above,false);
assert.equal(calc({wavelength:700}).collected,0);
assert.equal(calc({wavelength:700}).stop,null);
assert.equal(calc({wavelength:P.HC/4.3}).above,false);
assert.ok(calc({wavelength:P.HC/4.3*0.999}).above);
assert.equal(calc({irradiance:0}).collected,0);
close(calc({irradiance:10}).saturation,2*calc().saturation);
close(calc({irradiance:10}).stop,calc().stop);
close(calc({wavelength:200}).saturation/calc().saturation,200/250);
assert.ok(calc({wavelength:200}).k>calc().k);
assert.ok(calc({phi:4.64}).k<calc().k);
close(calc({voltage:2}).collected,calc().saturation);
close(calc({voltage:-calc().stop/2}).collected,calc().saturation/2);
assert.equal(calc({voltage:-calc().stop}).collected,0);
assert.equal(calc({voltage:-8}).collected,0);
close(calc().saturation,P.AREA*P.QE*P.defaults.irradiance/calc().energy);
assert.throws(()=>calc({wavelength:0}),/Invalid physical inputs/);
assert.throws(()=>calc({irradiance:-1}),/Invalid physical inputs/);
for(const s of pe.matchAll(/<script(?:\s[^>]*)?>([\s\S]*?)<\/script>/g))new vm.Script(s[1]);
for(const id of ['material','wave','irr','voltage','theme'])assert.match(pe,new RegExp('for="'+id+'"'));
assert.match(pe,/<button type="button" id="reset">Reset/);
assert.match(pe,/role="status" aria-live="polite"/);
assert.doesNotMatch(pe,/<script[^>]+src=/);
const black=read('_static/blackbody-radiation-v1.3.html');
const start=black.indexOf('const BK_H='), end=black.indexOf('/* ---- band fractions',start);
assert.ok(start>=0&&end>start);
const B=vm.runInNewContext(black.slice(start,end)+'\n({bkI,bkInu,bkIrj,bkIwien,bkInuRj,bkLamMax,bkNuMax,bkM,bkB,BK_SIGMA,BK_B,BK_C})');
close(B.BK_SIGMA,5.670374419e-8); close(B.bkLamMax(5000),579.554391e-9);
close(B.bkLamMax(6000)/B.bkLamMax(3000),.5);
close(B.bkM(6000)/B.bkM(3000),16);
for(const T of [300,3000,5000,5772,10000]){
 const peak=B.bkLamMax(T);
 assert.ok(B.bkI(peak,T)>B.bkI(peak*.99,T));
 assert.ok(B.bkI(peak,T)>B.bkI(peak*1.01,T));
 close(B.bkB(peak,T)*Math.PI,B.bkI(peak,T));
 close(B.bkInu(B.BK_C/peak,T)*B.BK_C/peak**2,B.bkI(peak,T));
 // Integrate actual per-wavelength exitance over log wavelength.
 let total=0;const a=Math.log(peak*.005),b=Math.log(peak*1e4),n=20000,step=(b-a)/n;
 for(let i=0;i<n;i++){const l=Math.exp(a+(i+.5)*step);total+=B.bkI(l,T)*l*step;}
 close(total,B.bkM(T),1e-6);
}
const T=5000,l=B.bkLamMax(T);
close(B.bkI(l*1e5,T)/B.bkIrj(l*1e5,T),1,3e-5);
assert.ok(B.bkIrj(l/10,T)>1000*B.bkI(l/10,T));
close(B.bkIwien(l/10,T)/B.bkI(l/10,T),1);
assert.ok(B.bkInuRj(1e18,T)>B.bkInu(1e18,T));
assert.match(black,/id="bkReset"/);assert.match(black,/id="themeBtn"/);
assert.match(black,/data-mode="sandbox"/);assert.match(black,/data-mode="modes"/);
const nb=JSON.parse(read('Chapter_3/experimental-quantum-physics.ipynb'));
const text=nb.cells.map(c=>c.source.join('')).join('\n');
for(const asset of ['blackbody-radiation-v1.3.html','photoelectric-effect.html']){
 assert.ok(text.includes('src="../_static/'+asset));
 assert.ok(text.includes('href="../_static/'+asset));
}
assert.ok(text.includes('fig-photoelectric-stopping-potential'));
assert.ok(text.includes('blackbody-spectrum-fig'));
console.log('PASS: photoelectric threshold, work functions, photon flux, intensity, collector response/reset defaults; blackbody Planck/Wien/Stefan–Boltzmann, spectral units/integrals and classical limits; integration and static accessibility checks.');
const loadModel=(file,fn)=>vm.runInNewContext(read('_static/'+file).match(/<script id="physics-model">([\s\S]*?)<\/script>/)[1]+'\n'+fn);
const hy=loadModel('hydrogen-spectral-series.html','hydrogen');
close(hy(2,3).wavelength,656.47,0.0001);close(hy(1,2).wavelength,121.57,0.0001);
for(let n=1;n<=5;n++){let prev=Infinity;for(let k=n+1;k<=20;k++){const r=hy(n,k);assert.ok(r.wavelength<prev&&r.wavelength>r.limit);close(r.energy*r.wavelength,1239.841984);prev=r.wavelength;}close(hy(n,Infinity).wavelength,hy(n,20).limit);assert.ok(hy(n,100000).wavelength/hy(n,Infinity).wavelength-1<1e-8);}
assert.equal(hy(1,2).region,'Ultraviolet');assert.equal(hy(2,3).region,'Visible');assert.equal(hy(3,4).region,'Infrared');assert.throws(()=>hy(2,2));
const co=loadModel('compton-scattering.html','({compton,REST,LC,HC})');
for(const E of [1,25,511,1000]){let last=-1;for(let a=0;a<=180;a++){const r=co.compton(E,a),t=a*Math.PI/180;close(r.out+r.kin,E);close(r.final*r.out,co.HC);close(r.p**2,r.kin*(r.kin+2*co.REST),1e-7);assert.ok(Math.abs(r.px+r.out*Math.cos(t)-E)<1e-9);assert.ok(Math.abs(r.py+r.out*Math.sin(t))<1e-9);assert.ok(r.kin>=last);last=r.kin;}assert.equal(co.compton(E,0).phi,null);assert.equal(co.compton(E,0).shift,0);close(co.compton(E,180).shift,2*co.LC);assert.equal(co.compton(E,180).phi,0);}
close(co.LC,0.00242631,1e-6);close(co.compton(25,90).shift,co.LC);assert.throws(()=>co.compton(25,181));
for(const file of ['hydrogen-spectral-series.html','compton-scattering.html']){assert.ok(text.includes('src="../_static/'+file));assert.ok(text.includes('](../_static/'+file+')'));}
console.log('PASS: hydrogen series, transitions and limits; Compton endpoints, energy and vector momentum conservation.');
