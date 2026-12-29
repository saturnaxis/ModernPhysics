"""Replot measured wavelengths from Moseley (1914), Tables I and II."""
import argparse
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "tools/data/moseley_1914.csv"
OUT = ROOT / "Design/candidates/moseley-v1.3.06.09.01"
C = 299792458.0
R = 10973731.568157
SCALE = 1e8
SERIES = (("K", "alpha", "o", "#ac3535"), ("K", "beta", "s", "#ac3535"), ("L", "alpha", "o", "#225c9e"), ("L", "beta", "s", "#225c9e"), ("L", "phi", "x", "#225c9e"), ("L", "gamma", "^", "#225c9e"))

def measured(series, line):
    with DATA.open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    return [(int(r["Z"]), r["element"], float(r[line+"_angstrom"])) for r in rows if r["series"] == series and r[line+"_angstrom"] and (line != "alpha" or r["alpha_status"] == "measured")]

def root_frequency(wavelength_angstrom):
    return np.sqrt(C / (np.asarray(wavelength_angstrom) * 1e-10)) / SCALE

def alpha_guide(z, series):
    factor, screening = {"K": (3/4, 1), "L": (5/36, 7.4)}[series]
    return np.sqrt(factor*C*R) * (np.asarray(z)-screening) / SCALE

def graph(out=OUT):
    plt.rcParams.update({"font.size":16, "mathtext.fontset":"dejavusans", "axes.labelsize":16, "xtick.labelsize":14, "ytick.labelsize":14, "axes.linewidth":1.6, "svg.hashsalt":"ModernPhysics-F09-1914", "font.family":"DejaVu Sans", "savefig.facecolor":"white", "axes.facecolor":"white"})
    fig = plt.figure(figsize=(11.5,6), dpi=180)
    ax = fig.add_axes([.105,.14,.655,.80])
    ax.set(xlim=(4,25), ylim=(10,83), xlabel=r"Square root of frequency, $\sqrt{f}$ ($10^8\,\mathrm{Hz}^{1/2}$)", ylabel=r"Atomic number, $Z$")
    ax.set_xticks(np.arange(4,25,2)); ax.set_yticks(np.arange(10,81,10))
    ax.tick_params(direction="out", length=6, width=1.5)
    ax.grid(color="#c5ccd3", linewidth=.6, alpha=.65); ax.set_axisbelow(True)
    for s, color in (("K","#ac3535"),("L","#225c9e")):
        rows = measured(s,"alpha")
        z = np.linspace(rows[0][0],rows[-1][0],200)
        ax.plot(alpha_guide(z,s),z,ls="--",lw=1.7,color=color,alpha=.8,zorder=2)
    handles=[]
    for series,line,marker,color in SERIES:
        rows=measured(series,line)
        z,_,lam=zip(*rows)
        opt=dict(marker=marker,linestyle="none",color=color,markersize=5.0 if line=="alpha" else 4.5,markeredgewidth=1.35,markerfacecolor=color if line=="alpha" else "white")
        ax.plot(root_frequency(lam),z,zorder=3,**opt)
        handles.append(Line2D([],[],label=rf"${series}_{{\{line}}}$",**opt))
    for s,el,offset in (("K","Al",(-27,-6)),("K","Ag",(9,0)),("L","Zr",(-34,1)),("L","Au",(-37,5))):
        z,_,lam=next(r for r in measured(s,"alpha") if r[1]==el)
        ax.annotate(el,(root_frequency(lam),z),xytext=offset,textcoords="offset points",fontsize=14, color="#263443")
    # Legend and explanation live outside the physical graph.
    panel=fig.add_axes([.79,.14,.195,.80]); panel.axis("off")
    # Matplotlib fills columns first: order entries for paired, row-wise reading.
    legend=panel.legend(handles=[handles[i] for i in (0,2,4,1,3,5)],ncol=2,loc="upper left",bbox_to_anchor=(0,.85),frameon=False,handlelength=1.15,handletextpad=.35,columnspacing=.65,borderaxespad=0,labelspacing=.43,title="Measured lines",title_fontsize=16)
    panel.plot([.0,.19],[.39,.39],transform=panel.transAxes,ls="--",color="#526275",lw=1.7, clip_on=False)
    panel.text(.23,.39,"Approx. law",transform=panel.transAxes,va="center",fontsize=15)
    panel.text(0,.29,r"$K_\alpha:\ f\propto(Z-1)^2$" + "\n" + r"$L_\alpha:\ f\propto(Z-7.4)^2$",transform=panel.transAxes,va="top",linespacing=1.5)
    panel.text(0,.055,"Moseley (1914)\nTables I–II",transform=panel.transAxes,va="bottom",color="#425369",fontsize=14)
    fig.canvas.draw()
    renderer=fig.canvas.get_renderer()
    lb=legend.get_window_extent(renderer)
    assert lb.x0>=panel.bbox.x0-1 and lb.x1<=panel.bbox.x1+1, "Legend exceeds annotation panel width"
    assert lb.y1<=panel.bbox.y1 and lb.y0>panel.transAxes.transform((0,.45))[1], "Legend overlaps approximate-law annotation"
    entries=legend.get_texts()
    assert len(entries)==6
    for left,right in zip(entries[:3],entries[3:]):
        a,b=left.get_window_extent(renderer),right.get_window_extent(renderer)
        assert abs((a.y0+a.y1)-(b.y0+b.y1))<24 and a.x1<b.x0, f"Legend row misalignment: {a}, {b}"
    for artist in [*ax.texts,ax.xaxis.label,ax.yaxis.label,*panel.texts,*panel.get_legend().get_texts(),panel.get_legend().get_title(),*ax.get_xticklabels(),*ax.get_yticklabels()]:
        bbox=artist.get_window_extent(renderer)
        assert bbox.x0>=0 and bbox.y0>=0 and bbox.x1<=fig.bbox.x1 and bbox.y1<=fig.bbox.y1, f"Clipped: {artist.get_text()}"
    out.mkdir(parents=True,exist_ok=True)
    for ext in ("svg","png"):
        metadata={"Date":None,"Creator":"ModernPhysics"} if ext=="svg" else {"Software":"ModernPhysics"}
        fig.savefig(out/f"F09-moseley-experimental.{ext}",metadata=metadata)
    plt.close(fig)

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--out",type=Path,default=OUT)
    graph(parser.parse_args().out)
