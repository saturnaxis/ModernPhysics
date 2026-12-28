// Exhaustively verify all discrete control settings in the actual candidate.
const fs=require('node:fs'), path=require('node:path'), vm=require('node:vm'), assert=require('node:assert/strict');
const root=path.resolve(__dirname,'..');
const integrated=process.argv.includes('--integrated');
const lineweight=integrated||process.argv.includes('--lineweight');
const typography=lineweight||process.argv.includes('--typography');
const manifest=JSON.parse(fs.readFileSync(path.join(root,lineweight?'Design/CHAPTER04_RUTHERFORD_LINEWEIGHT_CANDIDATE.json':typography?'Design/CHAPTER04_RUTHERFORD_TYPOGRAPHY_CANDIDATE.json':'Design/CHAPTER04_RUTHERFORD_VIEWPORT_CANDIDATE.json'),'utf8'));
const hash=s=>require('node:crypto').createHash('sha256').update(s).digest('hex');
const old=fs.readFileSync(path.join(root,'Design/candidates/rutherford/rutherford-interactive.html'),'utf8');
const html=fs.readFileSync(path.join(root,integrated?'_static/rutherford-interactive.html':lineweight?'Design/candidates/rutherford/rutherford-interactive-v1.3.06.04.02.02.html':typography?'Design/candidates/rutherford/rutherford-interactive-v1.3.06.04.02.01.html':'Design/candidates/rutherford/rutherford-interactive-v1.3.06.04.02.html'),'utf8');
assert.equal(hash(old),manifest.accepted_sha256);
assert.equal(hash(html),manifest.candidate_sha256);
if(integrated){
  const baseline=JSON.parse(fs.readFileSync(path.join(root,'Design/CHAPTER04_RUTHERFORD_BASELINE.json'),'utf8'));
  assert.equal(baseline.interactive_accepted_source,manifest.candidate_source);
  assert.equal(baseline.sha256['_static/rutherford-interactive.html'],manifest.candidate_sha256);
  assert.equal(html,fs.readFileSync(path.join(root,manifest.candidate_source),'utf8'));
}
if(typography){
  assert.equal(hash(fs.readFileSync(path.join(root,manifest.previous_candidate_source),'utf8')),manifest.previous_candidate_sha256);
  assert.ok(html.includes('font-size="22"')&&html.includes('font-size="18"'));
  assert.ok(html.includes('font-size:1rem;overflow-wrap:anywhere')&&html.includes('p{font-size:1rem'));
  assert.ok(html.includes('viewBox="0 0 720 450"'));
}
if(lineweight){
  assert.match(html,/<path id="curve"[^>]*stroke-width="3.5"/);
  assert.match(html,/<path id="direction"[^>]*stroke-width="3.5"/);
  for(const id of ['impact','asym','closest'])assert.match(html,new RegExp('<path id="'+id+'"[^>]*stroke-width="1.5"'));
  assert.match(html,/<circle id="peri" r="5.5"/);
  assert.match(html,/<circle cx="390" cy="340" r="8"/);
  assert.match(html,/<marker id="arrow" markerUnits="userSpaceOnUse" markerWidth="31.5" markerHeight="31.5" viewBox="0 0 9 9"/);
}
assert.equal(manifest.status,'candidate; author acceptance required before promotion');
const scripts=s=>[...s.matchAll(/<script(?: id="model")?>([\s\S]*?)<\/script>/g)].map(m=>m[1]);
assert.equal(scripts(html)[0],scripts(old)[0],'accepted scientific model must be identical');
assert.equal(html.match(/<section class="controls"[\s\S]*?<\/section>/)[0],old.match(/<section class="controls"[\s\S]*?<\/section>/)[0],'controls and readout markup must remain identical');
assert.ok(html.includes('grid-template-columns:minmax(0,78fr) minmax(0,20fr);gap:2%;align-items:center'));
assert.ok(html.includes('@media(max-width:620px)'));
const elements={};
for(const [,id] of html.matchAll(/\bid="([^"]+)"/g))elements[id]={value:id==='b'?40:id==='energy'?5:'',attributes:{},listeners:{},setAttribute(k,v){this.attributes[k]=String(v);},addEventListener(k,f){this.listeners[k]=f;}};
const context=vm.createContext({document:{getElementById:id=>elements[id]},assert,console,typography,lineweight});
vm.runInContext(scripts(html).join('\n')+'\n'+String.raw`
assert.equal(view.scale,2);
assert.equal(X(1)-X(0),Y(0)-Y(1));
assert.equal(right,typography?690:675);assert.equal(bottom,390);
assert.equal(view.xmin,-160);assert.equal(view.xmax,150);
assert.equal(view.ymin,-25);assert.equal(view.ymax,160);
// Conservative SVG-unit text boxes for a local full-domain clearance test.
function textBox(text,x,y,size,anchor='start'){
  const w=[...text].length*size*.72;
  const left=anchor==='middle'?x-w/2:anchor==='end'?x-w:x;
  return {text,l:left,r:left+w,t:y-size,b:y+size*.25};
}
function labelClearance(b,p){
  const boxes=[];
  for(let n=-150;n<=150;n+=50)boxes.push(textBox(String(n),X(n),bottom+21,18,'middle'));
  for(const n of [-25,0,50,100,150])boxes.push(textBox(String(n),64,Y(n)+6,18,'end'));
  boxes.push(textBox('Au nucleus',400,362,22),textBox('b',109,Y(b/2)-7,22),textBox('rₘᵢₙ',X(p.x/2)-10,Y(p.y/2)+(lineweight?29:22),22,'end'),textBox('x (fm)',380,442,22,'middle'));
  boxes.push({text:'y (fm)',l:0,r:27.5,t:205-6*22*.72/2,b:205+6*22*.72/2});
  for(let i=0;i<boxes.length;i++){
    const a=boxes[i];
    if(lineweight){
      for(const [cx,cy,r] of [[X(p.x),Y(p.y),5.5],[X(0),Y(0),8]]){
        const nx=Math.max(a.l,Math.min(cx,a.r)),ny=Math.max(a.t,Math.min(cy,a.b));
        assert.ok(Math.hypot(nx-cx,ny-cy)>=r,JSON.stringify({b,p,a,cx,cy,r}));
      }
    }
    assert.ok(a.l>=0&&a.r<=720&&a.t>=0&&a.b<=450,JSON.stringify(a));
    for(const c of boxes.slice(i+1))assert.ok(!(Math.min(a.r,c.r)-Math.max(a.l,c.l)>0.5&&Math.min(a.b,c.b)-Math.max(a.t,c.t)>0.5),JSON.stringify({b,p,a,c}));
  }
}
let cases=0,minMargin=Infinity,maxY=0,minArrow=Infinity;
for(let b=0;b<=100;b++){
  for(let k=30;k<=100;k++){
    const K=k/10, p=model(b,K,0),pts=trajectory(b,K);
    // The full hyperbola is unbounded; the plotted branch enters and leaves
    // the fixed viewport. Periapsis, nuclear center and directional marker
    // must remain visible for every slider setting.
    assert.ok(inside(p,20),JSON.stringify({b,K,p}));
    if(typography)labelClearance(b,p);
    assert.ok(inside({x:0,y:0},20));
    minMargin=Math.min(minMargin,X(p.x)-view.left,right-X(p.x),Y(p.y)-view.top,bottom-Y(p.y));
    maxY=Math.max(maxY,p.y);
    assert.ok(!inside(pts[0])&&!inside(pts.at(-1)));
    assert.ok(pts.slice(0,500).some(q=>inside(q,20)));
    assert.ok(pts.slice(501).some(q=>inside(q,20)));
    assert.ok(pts.every(q=>q.y>=-1e-9),'UI must not access negative y');
    let entries=0,previous=false;
    for(const q of pts){let current=inside(q);if(current&&!previous)entries++;previous=current;}
    assert.equal(entries,1,'visible trajectory must be continuous');
    const a=outgoingArrow(pts);
    assert.ok(a,JSON.stringify({b,K,p}));
    const m=a.match(/^M([^,]+),([^L]+)L([^,]+),(.+)$/);
    assert.ok(m);
    const [x1,y1,x2,y2]=m.slice(1).map(Number);
    for(const [x,y] of [[x1,y1],[x2,y2]]){
      assert.ok(x>=view.left+20-1e-9 && x<=right-20+1e-9 && y>=view.top+20-1e-9 && y<=bottom-20+1e-9);
    }
    const arrowLen=Math.hypot(x2-x1,y2-y1);
    assert.ok(arrowLen>=(lineweight?30:18),JSON.stringify({b,K,arrowLen}));
    if(lineweight){
      const dx=(x2-x1)/arrowLen,dy=(y2-y1)/arrowLen;
      // Marker path's three vertices after rotation and 3.5x scale. A
      // 2.1-unit rounded stroke radius completes the conservative bounds.
      for(const [u,v] of [[-24.5,-10.5],[0,0],[-24.5,10.5]]){
        const x=x2+dx*u-dy*v,y=y2+dy*u+dx*v;
        assert.ok(x>=view.left+2.1&&x<=right-2.1&&y>=view.top+2.1&&y<=bottom-2.1,JSON.stringify({b,K,x,y}));
      }
    }
    minArrow=Math.min(minArrow,arrowLen);
    cases++;
  }
}
assert.equal(cases,7171);
assert.equal($('bv').textContent,'40 fm');assert.equal($('ev').textContent,'5.0 MeV');
$('b').value=0;$('energy').value=10;render();
assert.equal($('theta').textContent,'180.0°');
assert.equal($('ev').textContent,'10.0 MeV');
$('reset').listeners.click();
assert.equal($('bv').textContent,'40 fm');assert.equal($('ev').textContent,'5.0 MeV');
console.log(JSON.stringify({cases,minimumPeriapsisMarginPx:minMargin,maximumPeriapsisYfm:maxY,minimumArrowLengthPx:minArrow}));
`,context);
