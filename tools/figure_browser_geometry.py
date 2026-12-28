"""Measure image sizing against the CSS content box, not its border box."""

MEASURE = '''p=>{const i=p.querySelector('img'),a=i.getBoundingClientRect(),b=p.getBoundingClientRect(),s=getComputedStyle(p);
const left=b.left+parseFloat(s.borderLeftWidth)+parseFloat(s.paddingLeft),right=b.right-parseFloat(s.borderRightWidth)-parseFloat(s.paddingRight);
return {loaded:i.complete&&i.naturalWidth>0,w:a.width,h:a.height,left:a.left,right:a.right,pl:left,pr:right,outerWidth:b.width,nw:i.naturalWidth,nh:i.naturalHeight,viewport:innerWidth,vh:innerHeight,alt:i.alt}}'''


def assert_geometry(g, *, wide=False):
    assert g['loaded'] and g['alt'], g
    assert min(g['w'], g['h'], g['nw'], g['nh'], g['pr']-g['pl']) > 0, g
    ratio = g['nw']/g['nh']
    assert abs(g['w']/g['h']-ratio) < .02, g
    available = g['pr']-g['pl']
    expected = min(available, 900) if wide else min(available, g['nw'], .6*g['vh']*ratio)
    assert abs(g['w']-expected) < 3, g
    assert abs((g['left']+g['right'])/2-(g['pl']+g['pr'])/2) < 3, g
    assert g['left'] >= max(0,g['pl'])-2 and g['right'] <= min(g['pr'],g['viewport'])+2, g
