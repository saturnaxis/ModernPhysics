/* DOM contract: actual browser geometry and clipboard integration are separate hosted gates. */
const assert = require('node:assert/strict');
const vm = require('node:vm');
const fs = require('node:fs');
const path = require('node:path');
const source = fs.readFileSync(path.join(__dirname,'../_static/code-wrap.js'),'utf8');
// Expose pure functions inside the test VM only. No production globals.
const testSource=source.replace("  if (document.readyState === 'loading')","  globalThis.wrapTest={separators,chooseBreaks};\n  if (document.readyState === 'loading')");
function classes() {
  const set = new Set();
  return {contains: x=>set.has(x),add: x=>set.add(x),toggle(x,force){if(force)set.add(x);else set.delete(x)}};
}
function button() {
  const attrs = {}, events = {};
  return {attrs, events, setAttribute(k,v){attrs[k]=v},addEventListener(k,v){events[k]=v},click(){events.click()}};
}
function fixture(storage,readyState='complete',denied=false) {
  const documentElement={classList:classes()}, handlers={};
  const boxes=Array.from({length:3},()=>({classList:classes(),children:[],append(b){this.children.push(b)}}));
  const pre=boxes.map((box,i)=>({textContent:'    print("abc")\n    x=2',closest(sel){return sel==='.cell_output'?(i===2?{}:null):box}}));
  const document={documentElement,readyState,querySelectorAll(){return pre},createElement(tag){if(tag==='canvas')return {getContext(){return null}};assert.equal(tag,'button');return button()},addEventListener(k,v){handlers[k]=v}};
  const localStorage={getItem(k){if(denied)throw Error('denied');return storage[k]??null},setItem(k,v){if(denied)throw Error('denied');storage[k]=v}};
  const context={document,localStorage};
  vm.runInNewContext(testSource,context);
  if(readyState==='loading')handlers.DOMContentLoaded();
  return {root:documentElement.classList,boxes,pre,buttons:boxes.slice(0,2).map(b=>b.children[0]),helpers:context.wrapTest};
}
const saved={};
let f=fixture(saved,'loading');
assert.equal(f.boxes[2].children.length,0);
assert(f.root.contains('etamu-wrap'));
assert(f.buttons.every(b=>b.attrs['aria-pressed']==='true' && b.type==='button' && b.innerHTML.includes('aria-hidden="true"') && b.attrs['aria-label']));
f.buttons[0].click();
assert(!f.root.contains('etamu-wrap') && f.buttons.every(b=>b.attrs['aria-pressed']==='false'));
assert.equal(saved['ModernPhysics.codeWrap'],'off');
assert(f.pre.every(p=>p.textContent==='    print("abc")\n    x=2'));
f=fixture(saved);
assert(!f.root.contains('etamu-wrap'));
f.buttons[1].click();
assert(f.root.contains('etamu-wrap') && saved['ModernPhysics.codeWrap']==='on');
f=fixture({},'complete',true);
f.buttons[0].click();
assert(!f.root.contains('etamu-wrap'));
console.log('PASS: initialization, icon/accessible state, global toggles, persisted preference, source preservation, output exclusion and denied storage.');
// Match the IntroPhysics example exactly, including nested and quoted commas.
const {separators,chooseBreaks}=f.helpers;
const sample="    ax.scatter([left,right],[speed,speed],facecolors='white',edgecolors='tab:blue',s=s,zorder=4)";
const points=Array.from(separators(sample),end=>({end}));
assert.deepEqual(points.map(p=>p.end),[28,42,61,83,87]);
let cuts=Array.from(chooseBreaks(sample,points,94),c=>c.point.end);
assert.deepEqual(cuts,[83]);
assert.equal(sample.slice(cuts[0]),'s=s,zorder=4)');
assert.equal(chooseBreaks(sample,points,105).length,0);
assert.equal(chooseBreaks(sample,points,sample.length).length,0);
const tricky='f([1,2], "a,b", g(1,2), x=3) # , ignored';
assert.deepEqual(Array.from(separators(tricky)),[8,15,23]);
const long='f("'+'a'.repeat(200)+'", x=1)';
assert.equal(chooseBreaks(long,Array.from(separators(long),end=>({end})),40).length,0);
const smaller=Array.from(chooseBreaks(sample,points,45),c=>c.point.end);
assert(smaller.length>=2 && smaller.every((cut,i)=>i===0||cut>smaller[i-1]));
console.log('PASS: argument-aware wrap selection, nested/quoted separators, short continuation, exact-fit, resize and oversized fallback.');
