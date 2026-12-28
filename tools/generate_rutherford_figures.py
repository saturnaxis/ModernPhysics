"""Generate unintegrated Chapter 4 candidate artwork from the reference model."""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Arc
from rutherford_model import Rutherford

OUT = Path(__file__).resolve().parents[1] / 'Design/candidates/rutherford'
MODEL = Rutherford(1, .5, 1)  # dimensionless a = 1, v = 1
BLUE, RED, GRAY = '#17639b', '#b64136', '#555b63'
plt.rcParams.update({'font.size': 16, 'axes.labelsize': 16, 'xtick.labelsize': 14, 'ytick.labelsize': 14, 'mathtext.fontset': 'cm', 'svg.hashsalt': 'rutherford-v1', 'axes.linewidth': 1.2})

def arrow(ax, start, end, color=GRAY, lw=2.2, both=False):
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle='<->' if both else '->', mutation_scale=16, color=color, linewidth=lw, shrinkA=0, shrinkB=0))

def setup(ax, xlim, ylim):
    ax.set(xlim=xlim, ylim=ylim, aspect='equal'); ax.axis('off')

def path(ax,b,color=BLUE):
    p, _, _ = MODEL.state(b, np.linspace(-4,4,1801)); p /= MODEL.a
    ax.plot(*p.T, color=color, lw=2.5)
    # arrow at visible outgoing location, using actual tangent
    mask = (p[:,0]>ax.get_xlim()[0]+.4)&(p[:,0]<ax.get_xlim()[1]-.4)&(p[:,1]>ax.get_ylim()[0]+.4)&(p[:,1]<ax.get_ylim()[1]-.4)
    idx=np.flatnonzero(mask)[-1];
    if b == 4: idx -= 45
    arrow(ax,p[idx-10],p[idx],color,2.5)
    return p

def nucleus(ax):
    ax.plot(0,0,'o',ms=9,color=RED,zorder=5); ax.annotate('Target nucleus',(0,0),xytext=(8,-15),textcoords='offset points',fontsize=16)

def save(fig,name):
    OUT.mkdir(parents=True,exist_ok=True)
    for ext in ('svg','png'):
        fig.savefig(OUT/f'{name}.{ext}',dpi=180,facecolor='white',metadata={'Date':None} if ext=='svg' else {'Software':'ModernPhysics'})
    plt.close(fig)

def f03():
    fig,(ax,tri)=plt.subplots(1,2,figsize=(10,4.5),gridspec_kw={'width_ratios':[2.25,1]}); fig.subplots_adjust(left=.025,right=.98,bottom=.06,top=.88,wspace=.08)
    setup(ax,(-9,7),(-1.6,9)); setup(tri,(-.6,3.9),(-.9,3.6))
    b=2.5; theta=MODEL.angle(b); p,_,_=MODEL.state(b,0); p=p/MODEL.a; unit=p/np.linalg.norm(p)
    ax.set_title('(a) Coulomb trajectory',loc='left',fontsize=16); tri.set_title('(b) Momentum vectors',loc='left',fontsize=16)
    ax.plot([-9,7],[0,0],ls='-.',color=GRAY,lw=1.15); ax.plot([-9,7],[b,b],ls='--',color=GRAY,lw=1.15)
    ax.plot([0,8*np.cos(theta)],[0,8*np.sin(theta)],ls='--',color=GRAY,lw=1.15)
    arrow(ax,(0,0),unit*8,GRAY); ax.text(*(unit*8+[-.4,.1]),r"$z'$",ha='right')
    path(ax,b); nucleus(ax); arrow(ax,(-7.5,0),(-7.5,b),both=True); ax.text(-7.9,b/2,r'$b$',ha='right')
    arrow(ax,(0,0),p,RED,both=True); ax.text(*(p*.55+[-.65,-.05]),r'$r_{\min}$',color=RED,ha='right'); ax.plot(*p,'o',color=BLUE,ms=6)
    u=1.; pos,_,_=MODEL.state(b,u); pos=pos/MODEL.a; ax.plot([0,pos[0]],[0,pos[1]],color=GRAY,lw=1.15); ax.text(*(pos*.55+[.15,0]),r'$r$'); ax.plot(*pos,'o',color=BLUE,ms=4)
    ang=np.degrees(np.arctan2(unit[1],unit[0])); ang2=np.degrees(np.arctan2(pos[1],pos[0])); ax.add_patch(Arc((0,0),3.3,3.3,theta1=ang2,theta2=ang,color=GRAY)); mid=np.radians((ang+ang2)/2); ax.text(1.95*np.cos(mid),1.95*np.sin(mid),r'$\phi$')
    ax.add_patch(Arc((0,0),4.8,4.8,theta1=0,theta2=np.degrees(theta),color=GRAY)); ax.text(2.65*np.cos(theta/2),2.65*np.sin(theta/2),r'$\theta$')
    arrow(ax,(-8.6,b+.55),(-6.7,b+.55),BLUE); ax.text(-7.65,b+.8,r'$\vec p_i$',ha='center',color=BLUE)
    ax.text(3.3,8.3,r'$\vec p_f$',color=BLUE)
    O=np.array([0.,0.]); I=np.array([3.,0.]); F=3*np.array([np.cos(theta),np.sin(theta)])
    arrow(tri,O,I,BLUE,2.5); arrow(tri,O,F,BLUE,2.5); arrow(tri,I,F,RED,2.5)
    tri.text(1.5,-.35,r'$\vec p_i$',ha='center',color=BLUE); tri.text(*(F*.5+[-.25,.15]),r'$\vec p_f$',ha='right',color=BLUE); tri.text(*((I+F)/2+[.25,.1]),r'$\Delta\vec p$',color=RED)
    tri.add_patch(Arc(O,1.5,1.5,theta1=0,theta2=np.degrees(theta),color=GRAY)); tri.text(.95*np.cos(theta/2),.95*np.sin(theta/2),r'$\theta$'); tri.text(1.5,3.05,r'$p_i=p_f$',ha='center'); tri.text(1.5,-.92,r'$\Delta\vec p=\vec p_f-\vec p_i$',ha='center',fontsize=16)
    save(fig,'F03-alpha-scattering')

def f04():
    fig,(ax,detail)=plt.subplots(1,2,figsize=(10,4.2),gridspec_kw={'width_ratios':[1.35,1]}); fig.subplots_adjust(left=.025,right=.98,bottom=.06,top=.88,wspace=.12)
    setup(ax,(-10,9),(-1.5,10)); setup(detail,(-7,6),(-1.5,9)); ax.set_title('(a) Varying impact parameter',loc='left',fontsize=16); detail.set_title('(b) Closest approach',loc='left',fontsize=16)
    for a in (ax,detail): a.axhline(0,color=GRAY,ls='-.',lw=1.15); nucleus(a)
    for b in (.55,1,2,4,6): path(ax,b)
    arrow(ax,(-9.5,7.3),(-7.8,7.3),BLUE); ax.text(-9.5,7.7,'Incident',color=BLUE,fontsize=16); fig.text(.28,.035,'Smaller $b$ → larger deflection',ha='center',fontsize=16)
    b=2.5; path(detail,b); p,_,_=MODEL.state(b,0); p=p/MODEL.a
    detail.axhline(b,color=GRAY,ls='--',lw=1.15); arrow(detail,(-5.8,0),(-5.8,b),both=True); detail.text(-6.1,b/2,r'$b$',ha='right'); arrow(detail,(0,0),p,RED,both=True); detail.plot(*p,'o',color=BLUE,ms=6); detail.text(*(p*.55+[-.55,0]),r'$r_{\min}$',ha='right',color=RED); detail.annotate('Undeflected path',xy=(2.5,b),xytext=(2.8,b-.75),ha='center',fontsize=16,color=GRAY,arrowprops=dict(arrowstyle='-',color=GRAY,lw=1.15)); detail.text(-4.9,8.1,'Deflected path',color=BLUE,fontsize=16)
    save(fig,'F04-impact-parameter')

if __name__=='__main__':
    f03(); f04()
