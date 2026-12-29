"""Offline math-mode labels: freeze MathText vector paths, then embed them in HTML."""
import argparse
import json
from pathlib import Path
from generate_moseley_interactive import ROOT, observations

CAND = ROOT/'Design/candidates/moseley-interactive-v1.3.07.04.01'
HTML = CAND/'moseley-interactive.html'
MATH = CAND/'math-labels.json'
TEX = {
    'root_axis': r'\sqrt{f}\ (10^{8}\,\mathrm{Hz}^{1/2})',
    'frequency_axis': r'f\ (10^{18}\,\mathrm{Hz})',
    'root_button': r'\sqrt{f}',
    'frequency_button': r'f',
}

def freeze_math():
    """Explicit regeneration only; normal preview generation uses frozen vector data."""
    from matplotlib.textpath import TextPath
    from matplotlib.font_manager import FontProperties
    from matplotlib.path import Path as MPath
    labels = {}
    for key,tex in TEX.items():
        p = TextPath((0,0),'$'+tex+'$',size=1,prop=FontProperties(math_fontfamily='dejavusans'))
        b = p.get_extents()
        # Convert Bezier glyph outlines to SVG, normalized top-left with y down.
        commands = []
        for coords,code in p.iter_segments(curves=True,simplify=False):
            if code == MPath.CLOSEPOLY:
                commands.append('Z')
                continue
            command = {MPath.MOVETO:'M',MPath.LINETO:'L',MPath.CURVE3:'Q',MPath.CURVE4:'C'}[code]
            xy = [(coords[i]-b.x0 if i%2==0 else b.y1-coords[i]) for i in range(len(coords))]
            commands.append(command+' '.join(f'{v:.6f}' for v in xy))
        labels[key] = {'tex':tex,'w':round(float(b.width),6),'h':round(float(b.height),6),'d':' '.join(commands)}
    MATH.write_text(json.dumps(labels,indent=2)+'\n')

def generate():
    t = (CAND/'moseley-template.html').read_text()
    labels = json.loads(MATH.read_text())
    assert {k:v['tex'] for k,v in labels.items()} == TEX
    for token,value in [('__OBSERVATIONS__',observations()),('__MATH_LABELS__',labels)]:
        assert t.count(token)==1
        t=t.replace(token,json.dumps(value,separators=(',',':')))
    return t

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--freeze-math',action='store_true')
    p.add_argument('--out',type=Path,default=HTML)
    a=p.parse_args()
    if a.freeze_math: freeze_math()
    a.out.write_text(generate())
