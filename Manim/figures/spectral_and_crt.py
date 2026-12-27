"""Reproducible Chapter 3 figures; run offline, not during the book build."""
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib import rcParams
from matplotlib.patches import Rectangle, Circle
from scipy.integrate import solve_ivp

ROOT = Path(__file__).resolve().parents[2] / 'Chapter_3'
fs_l, fs_xl, lw, ms = 'large', 'x-large', 2, 8
rcParams.update({'font.size': 12, 'mathtext.fontset': 'cm', 'xtick.labelsize': fs_l, 'ytick.labelsize': fs_l, 'axes.linewidth': lw, 'lines.linewidth': lw, 'lines.markersize': ms})
ink, blue, purple = '#202938', '#165eac', '#8b289a'

def crt_path():
    # Dimensionless example: q/m=-1, Ey=-0.14, Bz=-0.08, vx(0)=1.
    # Integrate using x as independent variable; x remains monotone.
    def rhs(x, state):
        y, vx, vy = state
        return [vy/vx, 0.08*vy/vx, (0.14-0.08*vx)/vx]
    xs = np.linspace(0, 3.4, 250)
    sol = solve_ivp(rhs, (0, 3.4), (0, 1, 0), t_eval=xs, rtol=1e-10, atol=1e-12)
    assert sol.success and np.all(sol.y[1] > 0)
    slope = sol.y[2,-1]/sol.y[1,-1]
    tail = np.linspace(xs[-1], 5.1, 60)
    return xs, sol.y[0], tail, sol.y[0,-1]+slope*(tail-xs[-1]), slope

def thomson():
    x,y,tail,yt,slope = crt_path()
    fig, ax = plt.subplots(figsize=(10.5,4.6), layout='constrained')
    ax.set_xlim(-1.85,5.65); ax.set_ylim(-1.35,1.85); ax.set_aspect('equal'); ax.axis('off')
    ax.add_patch(Rectangle((0,-0.94),3.4,1.88,facecolor='#eaf4ff',edgecolor='none',zorder=0))
    for yp in [-1,0.94]:
        ax.add_patch(Rectangle((0,yp),3.4,0.085,facecolor='#e44d49',edgecolor=ink,linewidth=1.3,zorder=3))
    for xx in np.linspace(.32,3.08,6):
        ax.text(xx,1.12,'+',color='#ab242a',ha='center',va='center',fontsize=fs_xl,weight='bold')
        ax.text(xx,-1.13,'−',color=blue,ha='center',va='center',fontsize=fs_xl,weight='bold')
        for yy in [-.60,.60]:
            ax.add_patch(Circle((xx,yy),.075,fill=False,edgecolor=blue,linewidth=1.4))
            ax.plot([xx-.052,xx+.052],[yy-.052,yy+.052],color=blue,lw=1)
            ax.plot([xx-.052,xx+.052],[yy+.052,yy-.052],color=blue,lw=1)
    for xx in [.59,1.69,2.25,2.80]:
        ax.annotate('',(xx,-.83),(xx,.83),arrowprops=dict(arrowstyle='-|>',color=purple,lw=1.5),zorder=1)
    ax.annotate('',(3.4,1.49),(0,1.49),arrowprops=dict(arrowstyle='<->',color=ink,lw=lw))
    ax.text(1.7,1.57,r'$\ell$',ha='center',fontsize=fs_xl)
    ax.annotate('',(5.45,0),(-1.6,0),arrowprops=dict(arrowstyle='->',color=ink,lw=1.5),zorder=1)
    ax.text(5.46,-.15,r'$x$',fontsize=fs_l);ax.plot([-1.4,0],[0,0],color=blue,lw=lw,zorder=4)
    ax.plot([0,5.1],[0,0],color=blue,lw=lw,alpha=.8,zorder=4)
    ax.plot(x,y,color=blue,lw=lw,ls='--',zorder=5)
    ax.plot(tail,yt,color=blue,lw=lw,ls='--',zorder=5)
    ax.annotate('',(tail[-1],yt[-1]),(tail[-6],yt[-6]),arrowprops=dict(arrowstyle='-|>',color=blue,lw=lw))
    ax.scatter([-1.4],[0],s=45,color=ink,zorder=7)
    ax.text(-1.4,.38,'Electron beam',ha='center',fontsize=fs_l)
    ax.text(-1.4,.15,r'$e^-$',ha='center',fontsize=fs_xl)
    ax.annotate('Deflected beam',xy=(4.55,np.interp(4.55,tail,yt)),xytext=(4.35,1.37),ha='center',fontsize=fs_l,arrowprops=dict(arrowstyle='->',color=ink,lw=1.2))
    ax.text(3.65,-.20,'Undeflected beam',fontsize=fs_l,color=blue)
    ax.text(3.65,-.53,'Field-free region',fontsize=fs_l,color=ink)
    ax.text(3.65,-.82,r'$\vec{E}=\vec{B}=0$',fontsize=fs_l,color=ink)
    ax.text(-1.68,-.66,r'$\vec{E}$ downward',color=purple,fontsize=fs_l)
    ax.text(-1.68,-.96,r'$\vec{B}$ into page',color=blue,fontsize=fs_l)
    fig.savefig(ROOT/'thomson_crt_schematic.png',dpi=240,facecolor='white')
    plt.close(fig)

BALMER = np.array([410.2,434.0,486.1,656.3])
COLORS = ['#8338d0','#414bdd','#00b8d5','#e52c34']
def spectra():
    # Approximate conventional visible Balmer wavelengths in air. Intensities and widths schematic.
    wave = np.linspace(380,700,3201)
    lines = np.exp(-0.5*((wave[:,None]-BALMER)/1.3)**2)
    strengths = np.array([.50,.66,.80,1.0])
    emission = lines@strengths
    absorption = 1-lines@(.9*strengths)
    return wave, lines, emission, absorption

def hydrogen():
    wave, lines, emission, absorption = spectra()
    # Use wavelength anchors to match the displayed colors of the Balmer lines.
    anchors = np.array([380,410.2,434,460,486.1,520,570,600,656.3,700])
    from matplotlib.colors import to_rgb
    colors = [to_rgb(s) for s in ['#6100a0',COLORS[0],COLORS[1],'#174bff',COLORS[2],'#00b642','#e5d800','#ff8100',COLORS[3],'#a70000']]
    rgb = np.array([np.interp(wave,anchors,np.array(colors)[:,j]) for j in range(3)]).T
    em_rgb = np.minimum(lines@np.array([to_rgb(s) for s in COLORS]),1)
    ab_rgb = rgb*absorption[:,None]
    fig, axs = plt.subplots(4,1,figsize=(9.3,6.5),sharex=True,gridspec_kw={'height_ratios':[.42,1,.42,1]},layout='constrained')
    for ax, data, title in [(axs[0],em_rgb,'Emission spectrum'),(axs[2],ab_rgb,'Absorption spectrum')]:
        ax.imshow(data[None,:,:],extent=(wave[0]-.05,wave[-1]+.05,0,1),aspect='auto',interpolation='nearest')
        ax.set_yticks([]);ax.set_title(title,loc='left',fontsize=fs_xl,weight='bold',color=ink)
        ax.tick_params(axis='x',length=0,labelbottom=False)
    for ax, data in [(axs[1],emission),(axs[3],absorption)]:
        ax.plot(wave,data,color=ink,lw=lw);ax.set_ylim(-.04,1.18);ax.set_ylabel('Relative intensity',fontsize=fs_l)
        ax.set_yticks([0,.5,1]);ax.grid(axis='y',color='0.85',lw=.5)
        for w in BALMER: ax.axvline(w,color='0.55',ls=':',lw=.8,zorder=0)
        ax.spines[['top','right']].set_visible(False)
    for w in BALMER: axs[1].text(w,1.08,f'{w:.1f}',ha='center',va='center',fontsize=fs_l,color=ink)
    axs[3].set_xticks([400,450,500,550,600,650,700]);axs[3].set_xlabel('Wavelength (nm)',fontsize=fs_xl)
    axs[3].set_xlim(380,700)
    fig.savefig(ROOT/'hydrogen_balmer_spectra_comparison.png',dpi=240,facecolor='white')
    plt.close(fig)

if __name__ == '__main__':
    thomson()
    from hydrogen_hybrid import hydrogen as hybrid_hydrogen
    hybrid_hydrogen()
