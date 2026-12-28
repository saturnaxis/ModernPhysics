'use strict';
// Browser-independent contract tests. Real layout is still gated by Playwright.
const assert = require('node:assert/strict'), fs = require('node:fs'), vm = require('node:vm'), path = require('node:path');
const root = path.join(__dirname, '..');
const html = fs.readFileSync(path.join(root, '_static/blackbody-radiation-v1.3.html'), 'utf8');
const test = fs.readFileSync(path.join(root, 'tools/test_interactive_browser.py'), 'utf8');
const measure = test.match(/ALIGNMENT = """([\s\S]*?)"""/)[1];
const align = html.match(/<script id="sandbox-independent-alignment">([\s\S]*?)<\/script>/)[1];
assert.ok(!html.includes('grid-template-rows:subgrid'));
const box = (top, height, width = 150) => ({top, bottom:top+height, left:0, right:width, width, height});
let offset = 0, wide = true, hidden = false, controlHeight = 400, callbacks = [];
const seen = {graphWrites:0};
const owner = id => ({id});
const heading = {getBoundingClientRect:()=>box(200,20),getClientRects:()=>[1],closest:()=>owner('view-sandbox')};
const graph = {getBoundingClientRect:()=>box(224,250,650),getClientRects:()=>[1],
    closest:s=>s==='section'?owner('view-sandbox'):{querySelector:()=>heading}};
const style = {getPropertyValue:()=>String(offset),setProperty:(key,value)=>{
    assert.equal(key,'--sandbox-control-offset');offset=parseFloat(value);
},removeProperty:()=>{offset=0;}};
const disclosures = [{open:true},{open:true}];
const controls = {getBoundingClientRect:()=>box(100+offset,controlHeight),getClientRects:()=>[1],
    style,closest:()=>owner('view-sandbox'),querySelectorAll:()=>disclosures};
const firstAside = {getBoundingClientRect:()=>box(0,0,0),getClientRects:()=>[],closest:()=>owner('view-walk')};
const grid = {getBoundingClientRect:()=>box(100,700,840),getClientRects:()=>[1],closest:()=>owner('view-sandbox'),
    querySelector:s=>s===':scope > aside'?controls:s==='#bkSpecCv'?graph:null,contains:e=>e===graph};
const section = {querySelector:s=>s===':scope > .grid'?grid:{},classList:{contains:()=>hidden},addEventListener:()=>{}};
const document = {querySelector:s=>({'#view-sandbox':section,'#view-sandbox > .grid':grid,'#bkSpecCv':graph,aside:firstAside}[s]||null)};
const ctx = {document,matchMedia:()=>({get matches(){return wide;},addEventListener:()=>{}}),
    requestAnimationFrame:f=>(callbacks.push(f),callbacks.length),window:{addEventListener:()=>{}},
    ResizeObserver:class {constructor(f){this.f=f;seen.resize=f;}observe(){}},
    MutationObserver:class {observe(){}}};
const drain=()=>{while(callbacks.length)callbacks.shift()();};
vm.runInNewContext(align,ctx);drain();
const metric = vm.runInNewContext('('+measure+')',ctx);
const args = {root:'#view-sandbox > .grid',graph:'#bkSpecCv',controls:':scope > aside'};
let m=metric(args);
assert.equal(m.firstAside.owner,'view-walk');assert.equal(m.firstAside.visible,false);
assert.equal(m.controls.owner,'view-sandbox');assert.equal(m.controls.visible,true);
assert.equal(m.centerDelta,0);assert.equal(offset,49);
assert.ok(disclosures.every(d=>!d.open));
assert.equal(m.graph.top,224);
controlHeight=600;seen.resize();drain();
assert.equal(offset,0);assert.equal(metric(args).graph.top,224); // no negative offset into toolbar
controlHeight=300;seen.resize();drain();assert.equal(metric(args).centerDelta,0);
wide=false;seen.resize();drain();assert.equal(offset,0);assert.ok(disclosures.every(d=>d.open));
wide=true;seen.resize();drain();assert.ok(disclosures.every(d=>!d.open));assert.equal(metric(args).centerDelta,0);
hidden=true;seen.resize();drain();assert.equal(offset,0);
console.log('PASS: scoped hidden-aside regression, independent control offset, tall-panel clamp, phone disclosure and mode-switch contracts (mock DOM).');
