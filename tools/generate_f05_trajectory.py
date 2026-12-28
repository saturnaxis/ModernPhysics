"""F05 revision: preserve the approved geometry and add one model trajectory."""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Wedge, FancyArrowPatch, Polygon
from matplotlib.collections import PolyCollection
from rutherford_model import Rutherford

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'Design/candidates/rutherford'
MODEL = Rutherford(1, .5, 1)  # normalized a=1; no experimental parameters implied
B, DB = 1.65, .65
THETA = MODEL.angle(B+DB)
DTHETA = MODEL.angle(B)-THETA
R = 3.0  # schematic detector radius, independent of incoming-panel scale
TILT = np.deg2rad(21)
B_EXAMPLE = 2.25 * MODEL.a
DETECTOR_RADIUS = 18 * MODEL.a
TRAJECTORY = '#286843'
BLUE, RED, GRAY, FILL = '#17639b', '#b64136', '#555b63', '#c5e2f3'
plt.rcParams.update({'font.size':16,'axes.labelsize':16,'xtick.labelsize':14,'ytick.labelsize':14,'mathtext.fontset':'cm','svg.hashsalt':'f05-1','svg.fonttype':'path'})

def project(xyz):
    """Orthographic projection, beam axis tilted toward viewer by TILT."""
    xyz = np.asarray(xyz)
    x,y,z = np.moveaxis(xyz,-1,0)
    return np.stack((x*np.cos(TILT)-z*np.sin(TILT),y),axis=-1)

def ring(theta, phi, r=R):
    theta,phi=np.broadcast_arrays(theta,phi)
    return np.stack((r*np.cos(theta),r*np.sin(theta)*np.cos(phi),r*np.sin(theta)*np.sin(phi)),axis=-1)

def arrow(ax,start,end,color=GRAY,both=False,lw=2.2):
    ax.add_patch(FancyArrowPatch(start,end,arrowstyle='<->' if both else '->',mutation_scale=16,color=color,linewidth=lw,shrinkA=0,shrinkB=0))

def arc(ax, radius, lo, hi, **kwargs):
    pts=project(ring(np.linspace(lo,hi,100),0,radius))
    ax.plot(*pts.T,**kwargs)

def example_trajectory():
    """Sample exact positive-b Coulomb trajectory to the finite detector sphere.

    The drawing compresses all physical lengths by one common scale R/r_detector.
    Only the detector-ring boundaries use the far-field scattering-angle limit.
    """
    a=MODEL.a
    d=np.hypot(a,B_EXAMPLE)
    u_exit=np.arccosh((DETECTOR_RADIUS-a)/d)
    u=np.linspace(-u_exit-.18,u_exit,1200)
    xy,velocity,_=MODEL.state(B_EXAMPLE,u)
    xyz=np.column_stack((xy,np.zeros(len(xy))))*R/DETECTOR_RADIUS
    return xyz,velocity


def draw(out=OUT):
    fig,(left,right)=plt.subplots(1,2,figsize=(9.1,4.9),gridspec_kw={'width_ratios':[.85,1.25]})
    fig.subplots_adjust(left=.025,right=.98,bottom=.14,top=.87,wspace=.14)
    for ax in (left,right):
        ax.set_aspect('equal'); ax.axis('off')
    left.set(xlim=(-2.85,3.10),ylim=(-3.05,3.05))
    right.set(xlim=(-3.25,3.95),ylim=(-3.25,3.25))
    fig.text(.025,.925,'(a) Incident annulus',ha='left')
    fig.text(.498,.925,'(b) Detector ring',ha='left')
    left.add_patch(Wedge((0,0),B+DB,0,360,width=DB,facecolor=FILL,edgecolor='none'))
    left.add_patch(Circle((0,0),B,fill=False,edgecolor=RED,lw=2))
    left.add_patch(Circle((0,0),B+DB,fill=False,edgecolor=BLUE,lw=2))
    left.plot(0,0,'o',ms=5,color=GRAY)
    # perpendicular radial dimensions in the incident plane
    arrow(left,(0,0),(B,0),RED,both=True)
    arrow(left,(B,0),(B+DB,0),BLUE,both=True)
    left.text(.8,.19,r'$b$',ha='center',color=RED)
    left.annotate(r'$db$',xy=(B+DB/2,0),xytext=(2.70,.84),color=BLUE,ha='center',arrowprops=dict(arrowstyle='-',lw=1.15,color=BLUE))
    fig.text(.226,.085,r'$d\sigma=2\pi b\,db$',ha='center')
    left.text(0,2.52,'View along beam',ha='center',color=GRAY)
    # Transparent geometric detector sphere and the exact band on its surface.
    right.add_patch(Circle((0,0),R,fill=False,edgecolor=GRAY,lw=1.15))
    phis=np.linspace(0,2*np.pi,181)
    angles=np.linspace(THETA,THETA+DTHETA,9)
    faces=[]
    for j in range(len(angles)-1):
        for i in range(len(phis)-1):
            xyz=ring([angles[j],angles[j],angles[j+1],angles[j+1]],[phis[i],phis[i+1],phis[i+1],phis[i]])
            faces.append(project(xyz))
    right.add_collection(PolyCollection(faces,facecolors=FILL,edgecolors='face',linewidths=.15))
    for angle,color in [(THETA,BLUE),(THETA+DTHETA,RED)]:
        pts=project(ring(angle,phis))
        right.plot(*pts.T,color=color,lw=2)
    right.axhline(0,color=GRAY,lw=1.15,ls='--',zorder=3)
    # The beam axis remains a construction line, not a head-on trajectory.
    xyz,_=example_trajectory()
    path=project(xyz)
    right.plot(*path.T,color=TRAJECTORY,lw=2.5,zorder=5,solid_capstyle='round')
    # Open arrows aligned with the actual incoming and outgoing path segments.
    for index in (150,1199):
        arrow(right,path[index-38],path[index],TRAJECTORY,lw=2.5)
        right.patches[-1].set_zorder(6)
    right.text(-2.12,.73,'Beam',ha='center',color=TRAJECTORY)
    right.plot(0,0,'o',ms=8,color=RED,zorder=6)
    right.annotate('Nucleus',xy=(0,0),xytext=(-.23,-.75),ha='right',color=RED,arrowprops=dict(arrowstyle='-',color=RED,lw=1.15),zorder=7)
    for angle,color in [(THETA,BLUE),(THETA+DTHETA,RED)]:
        p=project(ring(angle,0))
        right.plot([0,p[0]],[0,p[1]],ls='--',color=color,lw=1.2,zorder=4)
    arc(right,1.25,0,THETA,color=GRAY,lw=1.2,zorder=5)
    mid=project(ring(THETA/2,0,1.02))
    right.text(*mid,r'$\theta$',ha='center',va='center')
    arc(right,2.05,THETA,THETA+DTHETA,color=GRAY,lw=1.2,zorder=5)
    mid=project(ring(THETA+DTHETA/2,0,2.05))
    right.annotate(r'$d\theta$',xy=mid,xytext=(.32,2.18),ha='center',va='center',arrowprops=dict(arrowstyle='-',lw=1.15,color=GRAY),zorder=6)
    p=project(ring(THETA,0))
    right.text(p[0]*.72+.18,p[1]*.72-.15,r'$r$',color=GRAY,ha='left',zorder=5,bbox=dict(facecolor='white',edgecolor='none',pad=.4))
    # Meridional arc length, displaced outward for readability.
    arc(right,3.17,THETA,THETA+DTHETA,color=GRAY,lw=2.2,zorder=5)
    for ang in (THETA,THETA+DTHETA):
        q=project(ring(ang,0,3.07)); q2=project(ring(ang,0,3.28))
        right.plot([q[0],q2[0]],[q[1],q2[1]],color=GRAY,lw=1.2)
    right.text(2.48,2.73,r'$r\,d\theta$',ha='left')
    # Ring radius perpendicular to beam axis; separate dimension outside sphere.
    xdim=3.25
    right.plot([p[0],xdim],[p[1],p[1]],color=GRAY,lw=1.0,ls=':')
    arrow(right,(xdim,0),(xdim,p[1]),GRAY,both=True)
    right.text(xdim+.16,p[1]/2,r'$r\sin\theta$',rotation=90,va='center',ha='left')
    fig.text(.697,.085,r'$dA=2\pi r^2\sin\theta\,d\theta$',ha='center')
    fig.text(.5,.019,'Differential widths exaggerated; panel scales independent.',ha='center',fontsize=14,color=GRAY)
    out.mkdir(parents=True,exist_ok=True)
    for ext in ('svg','png'):
        fig.savefig(out/f'F05-differential-scattering-v1.3.06.05.01.{ext}',dpi=180,facecolor='white',metadata={'Date':None} if ext=='svg' else {'Software':'ModernPhysics'})
    plt.close(fig)

if __name__=='__main__':
    draw()
