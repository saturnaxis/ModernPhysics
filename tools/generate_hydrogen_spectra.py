"""F07 original calculated Balmer spectrum and schematic emission transitions."""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Rectangle, FancyArrowPatch

OUT=Path(__file__).resolve().parents[1]/'Design/candidates/hydrogen'
RH=1.096776e7  # m^-1, exactly the existing Chapter 3 hydrogen interactive
VISIBLE=(400,700)  # nm, Chapter 3 convention
BALMER=(3,4,5,6)
COLORS={3:'#e04745',4:'#009eae',5:'#625cda',6:'#9366d9'}
NAMES={3:r'H$\alpha$',4:r'H$\beta$',5:r'H$\gamma$',6:r'H$\delta$'}
SERIES={'Lyman':(1,(2,3,4)), 'Balmer':(2,BALMER), 'Paschen':(3,(4,5,6))}
GRAY='#555b63'
DARK='#12141a'
CONTINUUM=[(400,'#9566d0'),(440,'#6a6be4'),(470,'#327ed7'),(490,'#08b2b5'),(520,'#35a34a'),(560,'#9abd37'),(580,'#f4d835'),(600,'#ee8c2c'),(625,'#e34336'),(700,'#c83f50')]
plt.rcParams.update({'font.size':16,'axes.labelsize':16,'xtick.labelsize':14,'ytick.labelsize':14,'mathtext.fontset':'cm','svg.fonttype':'path','svg.hashsalt':'f07-hydrogen-v1'})

def wavelength(n,k):
    """Vacuum wavelength in nm for finite bound-to-bound emission."""
    if not (isinstance(n,(int,np.integer)) and isinstance(k,(int,np.integer)) and 0<n<k):
        raise ValueError('require integer levels 1 <= n < k')
    return 1e9/(RH*(1/n**2-1/k**2))

def save(fig,name,out):
    out.mkdir(parents=True,exist_ok=True)
    for ext in ('svg','png'):
        fig.savefig(out/f'{name}.{ext}',dpi=180,facecolor='white',metadata={'Date':None} if ext=='svg' else {'Software':'ModernPhysics'})
    plt.close(fig)

def continuum_cmap():
    return LinearSegmentedColormap.from_list('illustrative-visible', [((x-400)/300,c) for x,c in CONTINUUM],N=1024)

def spectrum(out=OUT):
    fig,ax=plt.subplots(figsize=(9.0,5.0))
    fig.subplots_adjust(left=.16,right=.965,bottom=.22,top=.87)
    fig.text(.5,.945,'Calculated hydrogen Balmer spectrum',ha='center',fontsize=18)
    ax.set(xlim=VISIBLE,ylim=(0,3.65),xlabel='Vacuum wavelength (nm)')
    ax.set_xticks(np.arange(400,701,50));ax.set_yticks([])
    ax.tick_params(axis='x',direction='out',length=5,width=1.2)
    for side in ('left','right','top'):ax.spines[side].set_visible(False)
    ax.spines['bottom'].set_linewidth(1.3)
    # Same calibrated x axis and same stroke widths; no intensity information.
    ax.add_patch(Rectangle((400,1.65),300,.75,color=DARK,ec='none'))
    cmap=continuum_cmap()
    ax.imshow(np.linspace(0,1,1000)[None,:],extent=(400,700,.42,1.17),origin='lower',aspect='auto',cmap=cmap,interpolation='bilinear',zorder=1)
    # Absorption is schematic for hydrogen with a population in n=2.
    ax.text(396,2.025,'Emission',ha='right',va='center',color=GRAY,clip_on=False)
    ax.text(396,.795,'Absorption\n($n=2$)',ha='right',va='center',color=GRAY,clip_on=False)
    for k in BALMER:
        x=wavelength(2,k)
        ax.plot([x,x],[1.65,2.4],color=COLORS[k],lw=2.5,solid_capstyle='butt',zorder=3,gid=f'emission-{k}')
        ax.plot([x,x],[.42,1.17],color=DARK,lw=2.5,solid_capstyle='butt',zorder=3,gid=f'absorption-{k}')
        y=3.2 if k==5 else 2.83
        ax.annotate(NAMES[k]+f'\n{x:.1f}',xy=(x,2.4),xytext=(x,y),ha='center',va='center',color='#252a30',linespacing=1.05,arrowprops=dict(arrowstyle='-',color=GRAY,lw=1.15),zorder=4)
    fig.text(.5,.035,'Illustrative colors and equal line heights/widths; not measured intensities.',ha='center',fontsize=14,color=GRAY)
    save(fig,'F07-hydrogen-balmer-spectrum',out)

def transitions(out=OUT):
    fig,ax=plt.subplots(figsize=(9.0,5.8))
    fig.subplots_adjust(left=.055,right=.98,bottom=.125,top=.87)
    fig.text(.5,.945,'Hydrogen emission transitions',ha='center',fontsize=18)
    ax.set(xlim=(0,10.5),ylim=(.6,7.15));ax.axis('off')
    for n in range(1,7):
        ax.plot([1.05,10.3],[n,n],color='#a6adb5',lw=1.15,zorder=1,gid=f'level-{n}')
        ax.text(.93,n,rf'$n={n}$',ha='right',va='center')
    xpos={'Lyman':[1.7,2.43,3.16],'Balmer':[4.13,4.86,5.59,6.32],'Paschen':[7.53,8.26,8.99]}
    for series,(n,upper) in SERIES.items():
        xs=xpos[series]
        center=np.mean(xs)
        region={'Lyman':'Ultraviolet','Balmer':'Visible examples','Paschen':'Infrared'}[series]
        ax.text(center,6.88,series,ha='center',va='center')
        ax.text(center,6.48,region,ha='center',va='center',fontsize=14,color=GRAY)
        for x,k in zip(xs,upper):
            color=COLORS[k] if series=='Balmer' else GRAY
            arrow=FancyArrowPatch((x,k),(x,n),arrowstyle='->',mutation_scale=16,linewidth=2.5,shrinkA=0,shrinkB=0,color=color,zorder=3)
            arrow.set_gid(f'{series}-{k}-to-{n}')
            ax.add_patch(arrow)
            if series=='Balmer':
                ax.text(x,n-.24,NAMES[k],ha='center',va='top',color=color,zorder=4)
    fig.text(.5,.065,'Absorption reverses the arrows.',ha='center',fontsize=16)
    fig.text(.5,.026,'Level spacing not to scale; UV and IR arrows are neutral.',ha='center',fontsize=14,color=GRAY)
    save(fig,'F07-hydrogen-transitions',out)

if __name__=='__main__':
    spectrum();transitions()
