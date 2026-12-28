"""Shared SVG geometry checks for candidate and active Rutherford presentations."""

def geometry(page, typography=False, lineweight=False):
    values = page.evaluate("""() => {
      const box = document.getElementById('plot').getBoundingClientRect();
      const contained = e => { const r=e.getBoundingClientRect();
        return r.left>=box.left-1 && r.right<=box.right+1 && r.top>=box.top-1 && r.bottom<=box.bottom+1; };
      const labels=[...document.querySelectorAll('#plot text')];
      const c=document.querySelector('#peri'), p=c.getBoundingClientRect();
      const matrix=document.getElementById('plot').getScreenCTM();
      const bounds=labels.map(e=>e.getBoundingClientRect());
      const overlaps=bounds.some((a,i)=>bounds.slice(i+1).some(b=>Math.min(a.right,b.right)-Math.max(a.left,b.left)>1 && Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)>1));
      const sizes=labels.map(e=>parseFloat(getComputedStyle(e).fontSize));
      const controls=document.querySelector('.controls'), caption=document.querySelector('main > p');
      return {labels:labels.every(contained), overlaps,sizes,controlFont:parseFloat(getComputedStyle(controls).fontSize),captionFont:parseFloat(getComputedStyle(caption).fontSize),controlOverflow:controls.scrollWidth>controls.clientWidth+1, peri:contained(c),
        aspect:Math.abs(matrix.a-matrix.d), pointWidth:p.width,
        path:document.getElementById('direction').getAttribute('d'),
        view:document.getElementById('plot').getAttribute('viewBox')};
    }""")
    assert values['labels'] and values['peri'], values
    assert values['aspect'] < 1e-6 and values['pointWidth'] > 0, values
    assert values['path'] and values['view'] == ('0 0 720 450' if typography else '0 0 700 430'), values
    if lineweight:
        assert page.locator('#curve').get_attribute('stroke-width') == '3.5'
        assert page.locator('#direction').get_attribute('stroke-width') == '3.5'
        assert page.locator('#peri').get_attribute('r') == '5.5'
        assert page.locator('#arrow').get_attribute('markerWidth') == '31.5'
        assert page.locator('#arrow').get_attribute('markerUnits') == 'userSpaceOnUse'
    if typography:
        assert not values['overlaps'] and not values['controlOverflow'], values
        assert set(values['sizes']) == {18,22} and values['controlFont'] == values['captionFont'] == 16, values

