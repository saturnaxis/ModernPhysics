"""Check approved classical-collapse assets, physics, source/HTML and browser contract."""
import ast
import hashlib
import json
import math
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REG = ROOT/'Design/CHAPTER04_CLASSICAL_COLLAPSE_ACCEPTED_BASELINE.json'
CHAPTER = ROOT/'Chapter_4/structure-of-the-atom.ipynb'
VIDEO = '../_static/videos/ClassicalAtomicCollapse.mp4'
POSTER = '../_static/images/ClassicalAtomicCollapse-poster.png'
TITLE = 'Watch: Classical atomic instability (0:25)'


def digest(b):
    return hashlib.sha256(b).hexdigest()


def objhash(value):
    return digest(json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode())


class Player(HTMLParser):
    def __init__(self):
        super().__init__()
        self.players = []
        self.links = []
        self.feed_started = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'video' and a.get('src') == VIDEO:
            self.players.append(a)
        if tag == 'a' and a.get('href') == VIDEO:
            self.links.append(a)


def check_player(text):
    p = Player()
    p.feed(text)
    assert len(p.players) == 1, 'exactly one accepted local animation required'
    a = p.players[0]
    assert a['poster'] == POSTER
    assert {'controls', 'loop', 'playsinline'} <= set(a) and 'autoplay' not in a
    assert a['preload'] == 'metadata' and a['width'] == '100%'
    assert a['style'] == 'max-width:900px; display:block; margin:auto;'
    label = a['aria-label']
    assert all(t in label for t in ('Bohr radius', '1.56', 'ten percent', 'Illustrative'))
    assert len(p.links) == 2, 'native fallback and visible direct link required'


def check_physics(scene):
    # Run only the audited numerical model, independently of Manim or a renderer.
    import numpy as np
    tree = ast.parse(scene)
    model = [n for n in tree.body if isinstance(n, (ast.Import, ast.ImportFrom, ast.Assign, ast.FunctionDef))
             and not (isinstance(n, ast.ImportFrom) and n.module == 'manim')]
    scope = {}
    exec(compile(ast.Module(body=model, type_ignores=[]), '<approved numerical model>', 'exec'), scope)
    a, k, t, m, c = (scope[k] for k in ('a0', 'kappa', 't_c', 'm', 'c'))
    assert math.isclose(t, 1.556177462630463e-11, rel_tol=1e-5)
    assert math.isclose(scope['U_STOP'], .999)
    u = np.linspace(0, scope['U_STOP'], 1001)
    r = a*scope['radius_fraction'](u)
    assert np.all(np.diff(r) < 0) and np.isclose(r[-1]/a, .1) and np.isclose(r[0]/a, 1)
    drdt = -a/(3*t)*(1-u)**(-2/3)
    power = 2*k**3/(3*m*m*c**3*r**4)
    assert np.max(np.abs(k/(2*r*r)*drdt + power)/power) < 1e-12


def prior_notebook_bytes():
    """Reverse only the exact accepted Chapter 4 delta for historical gates."""
    reg = json.loads(REG.read_text())
    from check_franck_hertz_video import prior_notebook_bytes as prior_franck_hertz
    raw = prior_franck_hertz().decode()
    cells = json.loads(raw)['cells']
    cell = next(''.join(c['source']) for c in cells if TITLE in ''.join(c['source']))
    assert digest(cell.encode()) == reg['accepted_cell_sha256']
    marker = '\n````{admonition} '+TITLE
    previous = cell[:cell.index(marker)].rstrip('\n').replace(
        reg['authorized_replacement_sentence'], reg['authorized_original_sentence'])
    def fragment(source):
        lines = source.splitlines(keepends=True)
        return ',\n'.join('    '+json.dumps(line, ensure_ascii=False) for line in lines)
    assert raw.count(fragment(cell)) == 1
    result = raw.replace(fragment(cell), fragment(previous), 1).encode()
    assert digest(result) == reg['prior_notebook_sha256'], 'historical reconstruction mismatch'
    return result


def verify_source():
    reg = json.loads(REG.read_text())
    for name, expected in reg['sha256'].items():
        assert digest((ROOT/name).read_bytes()) == expected, name
    nb = json.loads((ROOT/'Manim/Chapter04_manim.ipynb').read_text())
    scene = (ROOT/'Manim/chapter04_manim.py').read_text()
    assert ''.join(nb['cells'][3]['source']) == '%%writefile chapter04_manim/chapter04_manim.py\n'+scene
    check_physics(scene)
    nb = json.loads(CHAPTER.read_text())
    matches = [c for c in nb['cells'] if TITLE in ''.join(c['source'])]
    assert len(matches) == 1
    cell = ''.join(matches[0]['source'])
    assert digest(cell.encode()) == reg['accepted_cell_sha256']
    assert reg['authorized_replacement_sentence'] in cell and reg['authorized_original_sentence'] not in cell
    marker = '\n````{admonition} '+TITLE
    assert digest(cell[cell.index(marker):].encode()) == reg['presentation_sha256']
    check_player(cell)
    # Exact integration audit for this release; subsequent explicitly authorized
    # chapter development may change other cells, but not this accepted presentation.
    if (ROOT/'VERSION').read_text().strip() == reg['integrated_version']:
        assert len(nb['cells']) == len(reg['prior_chapter_cell_sha256'])
        assert objhash({k:v for k,v in nb.items() if k != 'cells'}) == reg['prior_chapter_metadata_sha256']
        i = reg['chapter_cell_index_at_integration']
        assert nb['cells'][i] == matches[0]
        for j, c in enumerate(nb['cells']):
            if i == j:
                old = dict(c)
                old['source'] = cell[:cell.index(marker)].rstrip('\n').replace(reg['authorized_replacement_sentence'], reg['authorized_original_sentence']).splitlines(keepends=True)
                assert objhash(old) == reg['prior_chapter_cell_sha256'][str(j)], 'unapproved edit in classical section'
            else:
                assert objhash(c) == reg['prior_chapter_cell_sha256'][str(j)], f'changed cell {j}'
    prior_notebook_bytes()
    print('Classical collapse: four accepted hashes, exact notebook/scene, 1001 energy-balance points and authorized presentation passed.')


def verify_rendered(html_root):
    html = (html_root/'Chapter_4/structure-of-the-atom.html').read_text()
    check_player(html)
    start = html.index('id="the-classical-atomic-model"')
    end = html.index('id="the-bohr-model-of-the-hydrogen-atom"')
    assert start < html.index('src="'+VIDEO+'"') < end
    assert TITLE in html[start:end] and 'Classical radiative instability.' in html[start:end]
    for url in (VIDEO, POSTER):
        p = (html_root/'Chapter_4'/url).resolve()
        assert p.is_file() and digest(p.read_bytes()) == json.loads(REG.read_text())['sha256'][url[3:]]
    print('Classical collapse: rendered §4.3 location, unnumbered native player and exact copied media passed.')


def verify_browser(browser, base_url):
    for width in (390, 820, 1440):
        for theme in ('light', 'dark'):
            page = browser.new_page(viewport={'width':width,'height':900}, color_scheme=theme)
            try:
                page.route('**/*', lambda route: route.continue_() if route.request.url.startswith(base_url) else route.abort())
                page.goto(base_url+'/Chapter_4/structure-of-the-atom.html', wait_until='domcontentloaded')
                page.evaluate('(theme)=>document.documentElement.dataset.theme=theme', theme)
                v = page.locator('video[src="'+VIDEO+'"]')
                assert v.count() == 1
                assert v.evaluate('e => e.closest(".admonition.tip") !== null && !e.closest("figure")')
                v.scroll_into_view_if_needed()
                page.wait_for_function("""e => e.readyState >= 1 && e.videoWidth === 1920 && e.videoHeight === 1080""", arg=v.element_handle(), timeout=15000)
                result = v.evaluate("""e => {const r=e.getBoundingClientRect(), p=e.closest('.admonition').getBoundingClientRect(); return {width:r.width,height:r.height,left:r.left,right:r.right,pl:p.left,pr:p.right,controls:e.controls,paused:e.paused,autoplay:e.autoplay,duration:e.duration,poster:e.getAttribute('poster'),label:e.getAttribute('aria-label')};}""")
                assert 0 < result['width'] <= 901 and abs(result['width']/result['height'] - 16/9) < .03, result
                assert result['left'] >= result['pl']-1 and result['right'] <= result['pr']+1, result
                assert result['controls'] and result['paused'] and not result['autoplay'] and result['poster']==POSTER and result['label']
                assert abs(result['duration']-25) < .05
                direct = page.get_by_role('link', name='Open the animation directly (MP4).')
                assert direct.count() == 1 and direct.is_visible() and direct.get_attribute('href') == VIDEO
                # Actual decoding on user activation, then pause; no autoplay.
                v.click(position={'x':10,'y':10})
                v.evaluate('e=>e.play()')
                page.wait_for_function('e=>e.currentTime>0.05 && !e.paused', arg=v.element_handle(), timeout=10000)
                v.evaluate('e=>e.pause()')
                print(f'Classical collapse: {width}px {theme}: player, metadata, playback and fallback passed.',flush=True)
            finally:
                page.close()
