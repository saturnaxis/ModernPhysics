"""Original F06 Bohr-model candidates: scale-true orbit radii and energy levels."""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch

OUT = Path(__file__).resolve().parents[1] / 'Design/candidates/bohr-layout-v1.3.06.07.04'
N = np.arange(1, 6)
A0_NM, E0_EV = .053, 13.6  # chapter's fixed-nucleus, rounded constants
BLUE, RED, GRAY = '#17639b', '#b64136', '#555b63'
plt.rcParams.update({'font.size':16, 'axes.labelsize':16, 'xtick.labelsize':14, 'ytick.labelsize':14, 'mathtext.fontset':'cm', 'svg.fonttype':'path', 'svg.hashsalt':'bohr-f06-layout-v2'})

def radii(n):
    return np.asarray(n)**2  # in units of a_o

def energies(n):
    return -E0_EV/np.asarray(n, dtype=float)**2

def save(fig, name, out):
    out.mkdir(parents=True, exist_ok=True)
    for ext in ('svg','png'):
        fig.savefig(out/f'{name}.{ext}',dpi=180,facecolor='white',metadata={'Date':None} if ext=='svg' else {'Software':'ModernPhysics'})
    plt.close(fig)

def orbital(out=OUT):
    plt.rcParams["svg.hashsalt"]="bohr-f06-layout-v2"
    fig,ax=plt.subplots(figsize=(11.5,6.0))
    fig.subplots_adjust(left=.025,right=.64,bottom=.035,top=.97)
    fig.text(.81,.72,'Bohr model: orbital radii',ha='center',fontsize=18)
    fig.text(.81,.61,r'$r_n=n^2a_o$',ha='center')
    fig.text(.81,.54,r'$a_o=0.053\ {\rm nm}$',ha='center')
    ax.set(xlim=(-27.2,27.2),ylim=(-26.5,29.3),aspect='equal')
    ax.axis('off')
    for n,r in zip(N,radii(N)):
        ax.add_patch(Circle((0,0),r,fill=False,lw=2.5,color=BLUE))
    ax.plot(0,0,'o',ms=6,color=RED,zorder=5)
    # Separate the compact inner labels and keep all model circles continuous.
    ax.annotate(r'$n=1$',xy=(-.71,-.71),xytext=(-4.0,-4.9),color=BLUE,ha='center',va='center',arrowprops=dict(arrowstyle='-',lw=1.15,color=GRAY),zorder=6)
    for n,y in [(2,6.3),(3,12.2),(4,20.5),(5,27.4)]:
        ax.annotate(r'$n='+str(n)+'$',xy=(0,radii(n)),xytext=(0,y),color=BLUE,ha='center',va='center',arrowprops=dict(arrowstyle='-',lw=1.15,color=GRAY),zorder=6)
    # One electron, on one allowed model orbit, not one particle per circle.
    angle=np.deg2rad(-35); electron=radii(3)*np.array([np.cos(angle),np.sin(angle)])
    ax.add_patch(FancyArrowPatch((0,0),electron,arrowstyle='<->',color=GRAY,linewidth=2.2,mutation_scale=16,shrinkA=0,shrinkB=0,zorder=4))
    ax.text(3.3,-4.4,r'$r_3$',color=GRAY,ha='center',va='center',zorder=6)
    ax.plot(*electron,'o',color=BLUE,ms=7,zorder=5)
    # A compact key eliminates crossed nucleus/electron callout lines.
    fig.text(.81,.43,'●  Nucleus (+e)',color=RED,ha='center',fontsize=16)
    fig.text(.81,.36,'●  Electron (−e)',color=BLUE,ha='center',fontsize=16)
    fig.text(.81,.27,'Electron wavelength:\n'+r'$\lambda_n=2\pi n a_o$',ha='center')
    fig.text(.81,.13,'Historical model; orbit radii\nto scale, particles not to scale.',ha='center',color=GRAY,fontsize=14)
    save(fig,'F06-bohr-orbital-radii',out)

def energy(out=OUT):
    plt.rcParams["svg.hashsalt"]="bohr-f06-layout-v2"
    fig,ax=plt.subplots(figsize=(11.5,6.0))
    fig.subplots_adjust(left=.085,right=.65,bottom=.055,top=.96)
    fig.text(.81,.66,'Bohr model: energy levels',ha='center',fontsize=18)
    fig.text(.81,.53,r'$E_n=-\dfrac{E_o}{n^2}$',ha='center')
    fig.text(.81,.41,r'$E_o=13.6\ {\rm eV}$',ha='center')
    ax.set(xlim=(0,5.3),ylim=(-14.4,1.45),ylabel='Energy (eV)')
    ax.set_xticks([]); ax.set_yticks(np.arange(-14,1,2))
    for side in ('top','right','bottom'): ax.spines[side].set_visible(False)
    ax.spines['left'].set_linewidth(1.4)
    ax.tick_params(axis='y',direction='out',length=5,width=1.2)
    ax.axhspan(0,1.45,color='#e8edf0',zorder=0)
    ax.axhline(0,color=GRAY,lw=1.25,ls='--')
    ax.text(2.7,.63,'Ionization limit ($n\\to\\infty$)',ha='center',va='center',color=GRAY)
    levels=energies(N)
    label_y={1:-13.6,2:-3.58,3:-2.58,4:-1.58,5:-.58}
    for n,e in zip(N,levels):
        ax.plot([1.3,2.85],[e,e],color=BLUE,lw=2.5,solid_capstyle='butt')
        y=label_y[int(n)]
        ax.plot([2.85,3.15],[e,y],color=GRAY,lw=1.1)
        val=f'{e:.1f}' if n<=2 else f'{e:.2f}'
        ax.text(3.23,y,rf'$n={n}$  ({val.replace("-","−")})',color=BLUE,ha='left',va='center')
    ax.add_patch(FancyArrowPatch((.72,levels[0]),(.72,0),arrowstyle='<->',mutation_scale=16,linewidth=2.2,color=RED,shrinkA=0,shrinkB=0))
    ax.text(.59,(levels[0])/2,'13.6 eV',color=RED,rotation=90,ha='right',va='center')
    ax.text(2.08,-13.05,'Ground state',ha='center',color=GRAY)
    fig.text(.81,.30,'First five levels shown;\nlinear energy scale.',ha='center',color=GRAY,fontsize=14)
    save(fig,'F06-bohr-energy-levels',out)

if __name__=='__main__':
    orbital(); energy()
