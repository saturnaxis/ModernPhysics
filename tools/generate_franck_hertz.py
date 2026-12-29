"""Original teaching schematic and manually digitized historical Curve 3."""
import argparse
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Circle, Rectangle
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "Design/candidates/franck-hertz-v1.3.06.10"
DATA = ROOT / "tools/data/franck_hertz_curve3_pixels.csv"
# Pixel-center coordinates in the 620 x 720 crop (+390+365) of primary PDF page 6 at 145 dpi.
# Original graph's four calibrated grid corners; no interpolation as observations.
X0, X15 = 5, 613
Y0, Y350 = 710, 9
INK, BLUE, RED, GRID = "#25354a", "#2265a5", "#ad3434", "#c9d2dc"
GOLD = "#b26a24"

def digitized():
    with DATA.open(newline="") as f:
        raw = np.array([(float(r["x_px"]),float(r["y_px"])) for r in csv.DictReader(f)])
    return (raw[:,0]-X0)*15/(X15-X0),(Y0-raw[:,1])*350/(Y0-Y350)

def style():
    plt.rcParams.update({"font.size":16,"axes.labelsize":16,"mathtext.fontset":"dejavusans","xtick.labelsize":14,"ytick.labelsize":14,"axes.linewidth":1.6,"font.family":"DejaVu Sans","svg.hashsalt":"ModernPhysics-FH-1914","savefig.facecolor":"white","axes.facecolor":"white"})

def save(fig, out, stem):
    fig.canvas.draw()
    renderer=fig.canvas.get_renderer()
    for ax in fig.axes:
        for artist in [*ax.texts,ax.xaxis.label,ax.yaxis.label,*(ax.get_xticklabels() if ax.axison else []),*(ax.get_yticklabels() if ax.axison else [])]:
            if not artist.get_visible() or not artist.get_text():
                continue
            b=artist.get_window_extent(renderer)
            assert b.x0>=0 and b.y0>=0 and b.x1<=fig.bbox.x1 and b.y1<=fig.bbox.y1, f"Clipped: {artist.get_text()}"
    out.mkdir(parents=True,exist_ok=True)
    for ext in ("svg","png"):
        meta={"Date":None,"Creator":"ModernPhysics"} if ext=="svg" else {"Software":"ModernPhysics"}
        fig.savefig(out/f"{stem}.{ext}",metadata=meta)
    plt.close(fig)

def arrow(ax, a, b, color=BLUE, lw=2.1, style="-|>", scale=16):
    ax.add_patch(FancyArrowPatch(a,b,arrowstyle=style,mutation_scale=scale,linewidth=lw,edgecolor=color,facecolor="white",shrinkA=0,shrinkB=0))

def apparatus(out=OUT):
    style()
    fig=plt.figure(figsize=(11.5,6),dpi=180)
    ax=fig.add_axes([.035,.055,.69,.90]);ax.set(xlim=(0,9),ylim=(0,6));ax.axis("off")
    # Coordinate convention: C (left), G (middle), A (right).
    c,g,a=1.35,5.95,7.55
    tube=FancyBboxPatch((.6,2.15),7.65,2.6,boxstyle="round,pad=.02,rounding_size=.45",fc="#f2f7fa",ec=INK,lw=1.8)
    ax.add_patch(tube)
    ax.text(4.45,4.45,"Mercury vapor (Hg)",ha="center",va="center",color=INK)
    # Cathode plate, separate heating filament, transparent grid and collector.
    ax.plot([c,c],[2.62,4.03],color=GOLD,lw=4.0,solid_capstyle="round")
    z=np.linspace(2.9,3.75,9); ax.plot(.96+.11*np.where(np.arange(9)%2,1,-1),z,color=RED,lw=2)
    ax.plot([.96,.73,.73],[2.9,2.9,2.45],color=INK,lw=1.2);ax.plot([.96,.73,.73],[3.75,3.75,4.05],color=INK,lw=1.2)
    ax.plot([g,g],[2.55,4.03],color=INK,lw=1.8,ls=(0,(2,2)))
    ax.add_patch(Rectangle((a-.07,2.55),.14,1.48,facecolor="#64748b",edgecolor=INK,lw=1.3))
    for x,y in [(2.35,3.82),(3.25,3.62),(4.12,3.75),(4.82,3.84),(5.42,2.38),(6.75,3.65)]:
        ax.add_patch(Circle((x,y),.11,ec="#8098a9",fc="#dce8ef",lw=1.3))
    # Representative electron trajectory and one excitation near the grid.
    for x1,x2 in [(c+.12,2.55),(2.75,4.15),(4.3,5.28)]:
        arrow(ax,(x1,3.18),(x2,3.18))
    ax.text(2.15,3.45,r"$e^-$",color=BLUE,ha="center")
    ax.add_patch(Circle((5.42,3.18),.13,ec=RED,fc="#ffe6cb",lw=1.6))
    ax.plot([5.42,5.42],[3.35,3.56],color=RED,lw=1.5);ax.text(5.42,3.65,r"Hg$^*$",ha="center",color=RED,fontsize=14)
    arrow(ax,(5.60,3.18),(6.42,3.18),color=BLUE,lw=1.7,style="->")
    # Separate collected and rejected cases, not a single trajectory branching.
    arrow(ax,(c+.12,2.73),(g-.13,2.73),color=BLUE,lw=1.6)
    arrow(ax,(g+.11,2.73),(a-.10,2.73),color=BLUE,lw=1.6)
    ax.text(3.55,2.38,"No excitation loss",color=BLUE,ha="center",fontsize=14)
    ax.text(6.48,3.00,"Stops",fontsize=14,color=BLUE,ha="center",va="top")
    # Electrode labels above tube (no overlapping callouts).
    for x, lab in ((c,"Cathode (C)"),(g,"Grid (G)"),(a,"Collector (A)")):
        ax.text(x,5.19,lab,ha="center",va="center",color=INK,fontsize=16)
        ax.plot([x,x],[4.75,4.98],color=INK,lw=1.1)
    # Show electrical potential connections below tube with labeled potentials.
    for x,y in ((c,2.62),(g,2.55),(a,2.55)):
        ax.plot([x,x],[y,1.45],color=INK,lw=1.5)
    ax.plot([c,c,g,g],[1.45,.88,.88,1.45],color=INK,lw=1.5)
    ax.plot([g,g,a,a],[1.45,.88,.88,1.45],color=INK,lw=1.5)
    # Voltage sources drawn in an interrupted wire, correct polarity.
    for x,sign in ((3.55,1),(6.73,-1)):
        ax.plot([x-.18,x+.18],[.88,.88],color="white",lw=4,zorder=3)
        ax.plot([x-.09,x-.09],[.88-(.22 if sign<0 else .12),.88+(.22 if sign<0 else .12)],color=INK,lw=2,zorder=4)
        ax.plot([x+.09,x+.09],[.88-(.22 if sign>0 else .12),.88+(.22 if sign>0 else .12)],color=INK,lw=2,zorder=4)
    ax.text(3.55,.34,r"$V=V_G-V_C$",ha="center",color=INK)
    ax.text(6.73,.34,r"$V_r=V_G-V_A$",ha="center",color=INK)
    ax.text(3.16,1.14,"−",ha="center",color=INK);ax.text(3.92,1.14,"+",ha="center",color=INK)
    ax.text(6.34,1.14,"+",ha="center",color=INK);ax.text(7.08,1.14,"−",ha="center",color=INK)
    ax.add_patch(Circle((a,1.63),.26,fc="white",ec=INK,lw=1.6,zorder=5));ax.text(a,1.63,r"$I$",ha="center",va="center",zorder=6)
    ax.text(a+.38,1.63,"Meter",ha="left",va="center",fontsize=14,color=INK)
    ax.text(.38,1.65,"Heater",ha="left",va="center",fontsize=14,color=RED);ax.plot([.95,.95,.72],[1.65,2.2,2.45],color=RED,lw=1.1)
    p=fig.add_axes([.75,.055,.235,.90]);p.axis("off")
    p.text(0,.89,"Acceleration",weight="bold",color=INK)
    p.text(0,.82,r"$V>0$"+"\nElectrons gain energy.",va="top",linespacing=1.4)
    p.text(0,.62,"Inelastic collision",weight="bold",color=INK)
    p.text(0,.55,r"$\Delta E\approx4.9\,\mathrm{eV}$"+"\nHg absorbs energy.",va="top",linespacing=1.4)
    p.text(0,.34,"Retarding region",weight="bold",color=INK)
    p.text(0,.27,r"$V_r\sim1.5\,\mathrm{V}$"+"\nLow-energy electrons\ndo not reach A.",va="top",linespacing=1.35)
    p.text(0,.04,"Schematic · not to scale",fontsize=14,color="#526275")
    save(fig,out,"F10-franck-hertz-apparatus")

def graph(out=OUT):
    style()
    fig=plt.figure(figsize=(11.5,6),dpi=180)
    ax=fig.add_axes([.105,.15,.655,.79])
    x,y=digitized()
    # Line segments connect the visible marker readings; not a fitted model.
    ax.plot(x,y,lw=1.6,color="#6785a0",zorder=2)
    ax.plot(x,y,linestyle="none",marker="o",ms=6.2,mew=1.5,mfc="white",mec=BLUE,zorder=3)
    ax.set(xlim=(-.15,15.35),ylim=(-4,365),xlabel=r"Accelerating voltage, $V$ (V)",ylabel=r"Collector current, $I$ (arb. units)")
    ax.set_xticks(np.arange(0,16,2.5));ax.set_yticks(np.arange(0,351,50))
    ax.tick_params(direction="out",length=6,width=1.5);ax.grid(color=GRID,lw=.7,alpha=.8);ax.set_axisbelow(True)
    arrow(ax,(x[7],291),(x[18],291),color=RED,lw=1.8,style="<->",scale=14)
    ax.text((x[7]+x[18])/2,302,r"$\Delta V\approx4.9\,\mathrm{V}$",ha="center",color=RED)
    p=fig.add_axes([.79,.15,.20,.79]);p.axis("off")
    p.plot([0,.19],[.86,.86],color="#6785a0",lw=1.6,transform=p.transAxes)
    p.plot([.095],[.86],marker="o",ms=6.2,mew=1.5,mfc="white",mec=BLUE,transform=p.transAxes)
    p.text(.23,.86,"Digitized markers",transform=p.transAxes,va="center",fontsize=14)
    p.text(0,.73,"Lines guide the eye.",transform=p.transAxes,va="top",fontsize=14,color=INK)
    p.text(0,.54,"Repeated maxima",transform=p.transAxes,va="top",weight="bold",fontsize=15,color=INK)
    p.text(0,.45,r"$e\,\Delta V\approx4.9\,\mathrm{eV}$",transform=p.transAxes,va="top")
    p.text(0,.24,"Franck & Hertz (1914)\nCurve 3",transform=p.transAxes,va="top",fontsize=14,color="#526275",linespacing=1.35)
    p.text(0,.08,"Approximate readings\nfrom the historical plot",transform=p.transAxes,va="top",fontsize=14,color="#526275",linespacing=1.25)
    save(fig,out,"F11-franck-hertz-curve3")

if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("--out",type=Path,default=OUT);args=parser.parse_args()
    apparatus(args.out);graph(args.out)
