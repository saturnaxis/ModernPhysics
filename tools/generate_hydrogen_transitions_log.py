"""F07 transition-only revision: exact binding energies on an inverted log axis."""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch
from matplotlib.ticker import FixedLocator, FuncFormatter, NullLocator
from scipy.constants import h,c,elementary_charge
import generate_hydrogen_spectra as original

OUT=original.OUT
# Same reduced-mass Rydberg constant as the accepted spectrum.
E0=original.RH*h*c/elementary_charge

def binding_energy(n):
    return E0/np.asarray(n,dtype=float)**2

def transitions(out=OUT):
    fig,ax=plt.subplots(figsize=(9.0,6.2))
    fig.subplots_adjust(left=.145,right=.905,bottom=.15,top=.79)
    fig.text(.5,.947,'Hydrogen emission transitions',ha='center',fontsize=18)
    ax.set(xlim=(.6,10.5),yscale='log',ylim=(16,.32),ylabel=r'Binding energy $B=-E_n$ (eV)')
    ax.set_xticks([]); ax.yaxis.set_major_locator(FixedLocator([.5,1,2,5,10])); ax.yaxis.set_major_formatter(FuncFormatter(lambda v,_:f'{v:g}'))
    ax.yaxis.set_minor_locator(NullLocator())
    ax.tick_params(axis='y',direction='out',length=5,width=1.2)
    ax.spines['left'].set_linewidth(1.3)
    for side in ('top','right','bottom'):ax.spines[side].set_visible(False)
    for n in range(1,7):
        b=binding_energy(n)
        ax.plot([.65,9.65],[b,b],color='#a6adb5',lw=1.15,zorder=1,gid=f'level-{n}')
        ax.text(9.82,b,rf'$n={n}$',ha='left',va='center')
    xpos={'Lyman':[1.35,2.08,2.81],'Balmer':[3.75,4.48,5.21,5.94],'Paschen':[7.1,7.83,8.56]}
    for series,(n,upper) in original.SERIES.items():
        xs=xpos[series]; center=np.mean(xs)
        region={'Lyman':'Ultraviolet','Balmer':'Visible examples','Paschen':'Infrared'}[series]
        ax.text(center,1.14,series,transform=ax.get_xaxis_transform(),ha='center',va='center')
        ax.text(center,1.065,region,transform=ax.get_xaxis_transform(),ha='center',va='center',fontsize=14,color=original.GRAY)
        for x,k in zip(xs,upper):
            color=original.COLORS[k] if series=='Balmer' else original.GRAY
            arrow=FancyArrowPatch((x,binding_energy(k)),(x,binding_energy(n)),arrowstyle='->',mutation_scale=16,linewidth=2.5,shrinkA=0,shrinkB=0,color=color,zorder=3)
            arrow.set_gid(f'{series}-{k}-to-{n}')
            ax.add_patch(arrow)
            if series=='Balmer':
                ax.text(x,binding_energy(n)*1.13,original.NAMES[k],ha='center',va='top',color=color,zorder=4)
    fig.text(.5,.090,'Absorption reverses the arrows.',ha='center',fontsize=16)
    fig.text(.5,.048,r'Logarithmic scale: $B_n\approx 13.6/n^2$ eV; zero binding energy is not shown.',ha='center',fontsize=14,color=original.GRAY)
    fig.text(.5,.017,'Arrow lengths are not proportional to photon energy; UV and IR arrows are neutral.',ha='center',fontsize=14,color=original.GRAY)
    original.save(fig,'F07-hydrogen-transitions-v1.3.06.07.01',out)

if __name__=='__main__':transitions()
