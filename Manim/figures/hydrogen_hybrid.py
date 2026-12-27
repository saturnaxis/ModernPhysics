"""Preserve supplied infographic artwork; replace only quantitative plot regions."""
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import to_rgb
from PIL import Image, ImageDraw
from matplotlib.patches import ConnectionPatch
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]/'Chapter_3'
BALMER=np.array([410.2,434.0,486.1,656.3])
COLORS=['#8d21e8','#3434ff','#00c6d7','#ef2028']
def hydrogen():
    im=Image.open(HERE/'backgrounds/hydrogen_original.webp').convert('RGB')
    w,h=im.size
    # Retain original headings, explanatory panels, borders and takeaway exactly.
    draw=ImageDraw.Draw(im)
    for x0,x1 in [(22,700),(741,1435)]:
        draw.rectangle((x0,198,x1,680),fill='white')
    im.save(HERE/'backgrounds/hydrogen_plot_free.png')
    fig=plt.figure(figsize=(w/100,h/100),dpi=100,facecolor='white')
    bg=fig.add_axes([0,0,1,1]); bg.imshow(im);bg.axis('off')
    wave=np.linspace(400,700,6001)
    lines=np.exp(-.5*((wave[:,None]-BALMER)/1.3)**2)
    strengths=np.array([.65,.8,.75,1.])
    emission=lines@strengths; absorption=1-lines@(.7*strengths)
    anchors=[400,410.2,434,460,486.1,520,570,600,656.3,700]
    rgb0=np.array([to_rgb(c) for c in ['#6700ac',COLORS[0],COLORS[1],'#174bff',COLORS[2],'#00c842','#e9df00','#ff8500',COLORS[3],'#b00000']])
    rgb=np.array([np.interp(wave,anchors,rgb0[:,j]) for j in range(3)]).T
    em=np.clip(lines@np.array([to_rgb(c) for c in COLORS]),0,1)
    ab=rgb*(1-.98*lines.max(axis=1))[:,None]
    for left,strip,curve,is_em in [(64,em,emission,True),(787,ab,absorption,False)]:
        def ax_at(top,height): return fig.add_axes([left/w,1-(top+height)/h,595/w,height/h])
        a=ax_at(210,95); b=ax_at(430,170)
        a.imshow(strip[None,:,:],extent=(399.975,700.025,0,1),aspect='auto',interpolation='nearest');a.set_yticks([])
        if is_em:
            for j,c in enumerate(COLORS): b.plot(wave,lines[:,j]*strengths[j],color=c,lw=2.5)
        else:
            b.imshow(rgb[None,:,:],extent=(399.975,700.025,0,1.1),aspect='auto',interpolation='nearest');b.fill_between(wave,curve,1.1,color='white');b.plot(wave,curve,color='black',lw=2)
        b.set_ylim(0,1.12);b.set_yticks([]);b.set_ylabel('Intensity',fontsize=15,fontstyle='italic');b.spines[['top','right']].set_visible(False)
        for ax in (a,b):
            ax.set_xlim(400,700);ax.set_xticks(np.arange(400,701,50));ax.tick_params(axis='x',labelsize=12,length=6);ax.set_xlabel('Wavelength (nm)',fontsize=15,fontstyle='italic',labelpad=2)
        for v in BALMER:
            b.axvline(v,color='0.5',ls='--',lw=.8,alpha=.6)
            fig.add_artist(ConnectionPatch((v,0),(v,1.12),'data','data',axesA=a,axesB=b,color='0.5',ls='--',lw=.8,alpha=.65,zorder=1))
    fig.savefig(ROOT/'hydrogen_balmer_spectra_comparison.png',dpi=100);plt.close(fig)
if __name__=='__main__': hydrogen()
