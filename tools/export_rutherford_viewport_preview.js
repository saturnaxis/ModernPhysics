// Export the actual SVG plot from the accepted or candidate HTML presentation,
// evaluated with the same JavaScript render function (no independent physics).
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const root=path.resolve(__dirname,'..'),folder=path.join(root,'Design/candidates/rutherford');
const lineweight=process.argv.includes('--lineweight');
const typography=lineweight||process.argv.includes('--typography');
const names=lineweight?['rutherford-interactive-v1.3.06.04.02.01.html','rutherford-interactive-v1.3.06.04.02.02.html']:typography?['rutherford-interactive-v1.3.06.04.02.html','rutherford-interactive-v1.3.06.04.02.01.html']:['rutherford-interactive.html','rutherford-interactive-v1.3.06.04.02.html'];
function plot(name,b,k,prefix,x,y){
  const html=fs.readFileSync(path.join(folder,name),'utf8'),els={};
  for(const [,id] of html.matchAll(/\bid="([^"]+)"/g))els[id]={value:id==='b'?b:id==='energy'?k:'',attributes:{},setAttribute(n,v){this.attributes[n]=String(v);},addEventListener(){}};
  vm.runInNewContext([...html.matchAll(/<script(?: id="model")?>([\s\S]*?)<\/script>/g)].map(m=>m[1]).join('\n'),{document:{getElementById:id=>els[id]}});
  let svg=html.match(/<svg id="plot"[\s\S]*?<\/svg>/)[0];
  const [,w,h]=svg.match(/viewBox="0 0 (\d+) (\d+)"/);
  svg=svg.replace('<svg id="plot"','<svg x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" id="plot"');
  for(const [id,e] of Object.entries(els)){
    if(e.innerHTML!==undefined)svg=svg.replace('<g id="'+id+'"></g>','<g id="'+id+'">'+e.innerHTML+'</g>');
    for(const [attr,v] of Object.entries(e.attributes))svg=svg.replace(new RegExp('(<[^>]*\\bid="'+id+'"[^>]*?)(/?>)'),(_,tag,end)=>tag.replace(new RegExp(' '+attr+'="[^"]*"'),'')+' '+attr+'="'+v+'"'+end);
  }
  // Prefix all IDs and references so the four extracted plots are independent.
  svg=svg.replace(/id="([^"]+)"/g,(_,id)=>'id="'+prefix+id+'"').replace(/url\(#([^)]*)\)/g,(_,id)=>'url(#'+prefix+id+')');
  for(const [token,color] of Object.entries({ink:'#24313e',blue:'#17639b',red:'#b64136',muted:'#626b75'}))svg=svg.replaceAll('var(--'+token+')',color);
  return svg;
}
let output='<svg xmlns="http://www.w3.org/2000/svg" width="1440" height="1010" viewBox="0 0 1440 1010" font-family="DejaVu Sans, sans-serif"><rect width="1440" height="1010" fill="white"/><g fill="#24313e" font-weight="bold" font-size="26"><text x="360" y="36" text-anchor="middle">Accepted viewport</text><text x="1080" y="36" text-anchor="middle">Revised viewport candidate</text></g>';
output+='<g fill="#24313e" font-size="19"><text x="720" y="68" text-anchor="middle">Default: b = 40 fm, K = 5 MeV</text><text x="720" y="543" text-anchor="middle">Largest closest-approach y: b = 100 fm, K = 3 MeV</text></g>';
output+=plot(names[0],40,5,'a',10,78)+plot(names[1],40,5,'b',730,78)+plot(names[0],100,3,'c',10,553)+plot(names[1],100,3,'d',730,553);
output+='<path d="M720 48V1000M10 522H1430" stroke="#d0d6dd" stroke-width="1"/></svg>';
if(typography)output=output.replace('width="1440" height="1010" viewBox="0 0 1440 1010"','width="1460" height="1030" viewBox="0 0 1460 1030"').replace('<rect width="1440" height="1010"','<rect width="1460" height="1030"').replace('Accepted viewport','Prior viewport typography').replace('Revised viewport candidate','Refined typography').replace('M720 48V1000M10 522H1430','M720 48V1020M10 532H1450').replace('y="543"','y="549"');
if(lineweight)output=output.replace('Prior viewport typography','Prior line and marker scale').replace('Refined typography','Refined line and marker scale');
fs.writeFileSync(process.argv[2],output);
