/* DOM contract: actual browser geometry and clipboard integration are separate hosted gates. */
const assert = require('node:assert/strict');
const vm = require('node:vm');
const fs = require('node:fs');
const path = require('node:path');
const source = fs.readFileSync(path.join(__dirname,'../_static/code-wrap.js'),'utf8');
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
  const document={documentElement,readyState,querySelectorAll(){return pre},createElement(tag){assert.equal(tag,'button');return button()},addEventListener(k,v){handlers[k]=v}};
  const localStorage={getItem(k){if(denied)throw Error('denied');return storage[k]??null},setItem(k,v){if(denied)throw Error('denied');storage[k]=v}};
  vm.runInNewContext(source,{document,localStorage});
  if(readyState==='loading')handlers.DOMContentLoaded();
  return {root:documentElement.classList,boxes,pre,buttons:boxes.slice(0,2).map(b=>b.children[0])};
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
