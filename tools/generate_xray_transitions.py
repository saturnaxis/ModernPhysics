"""Original F08 schematic; no element-specific energies or shell radii implied."""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch
OUT=Path(__file__).resolve().parents[1]/'Design/candidates/xray-v1.3.06.08'
BLUE='#17639b'; RED='#b64136'; GRAY='#555b63'; GREEN='#28765b'
plt.rcParams.update({'font.size':16,'mathtext.fontset':'cm','svg.fonttype':'path','svg.hashsalt':'f08-xray-v1'})
LEVELS={'K':0.8,'L':3.1,'M':4.3,'N':5.0}
TRANSITIONS=[('L','K',r'$K_\alpha$',BLUE),('M','K',r'$K_\beta$',RED),('M','L',r'$L_\alpha$',GREEN),('N','L',r'$L_\beta$',GRAY)]
def arrow(ax,a,b,color=GRAY):
    ax.add_patch(FancyArrowPatch(a,b,arrowstyle='->',mutation_scale=18,lw=2.2,color=color,shrinkA=0,shrinkB=0))
def panel(fig,y,h,title,lines):
    for dx,dy,fc,ec in [(0.004,-.007,'#dce2e8','none'),(0,0,'#edf3f8','#b8c9d9')]:
        fig.add_artist(FancyBboxPatch((.69+dx,y+dy),.285,h,boxstyle='round,pad=0.008,rounding_size=0.012',transform=fig.transFigure,facecolor=fc,edgecolor=ec,lw=.8,zorder=0))
    heading=fig.text(.832,y+h-.04,title,ha='center',va='top',color=BLUE,weight='bold',fontsize=16)
    body=fig.text(.832,y+h*.39,lines,ha='center',va='center',fontsize=16,linespacing=1.45)
    fig.canvas.draw()
    renderer=fig.canvas.get_renderer()
    for text in (heading,body):
        b=text.get_window_extent(renderer).transformed(fig.transFigure.inverted())
        assert b.x0 >= .70 and b.x1 <= .965 and b.y0 >= y+.012 and b.y1 <= y+h-.012, (text.get_text(), b.bounds)
    assert heading.get_window_extent(renderer).y0 > body.get_window_extent(renderer).y1
def save(fig,name,out):
    fig.canvas.draw()
    for text in fig.texts:
        b=text.get_window_extent(fig.canvas.get_renderer()).transformed(fig.transFigure.inverted())
        assert b.x0 >= .69 and b.x1 <= .975 and b.y0 >= .015 and b.y1 <= .99, (text.get_text(), b.bounds)
    out.mkdir(parents=True,exist_ok=True)
    for ext in ('svg','png'):
        fig.savefig(out/f'{name}.{ext}',dpi=180,facecolor='white',metadata={'Date':None} if ext=='svg' else {'Software':'ModernPhysics'})
    plt.close(fig)
def vacancy(out=OUT):
    fig,ax=plt.subplots(figsize=(11.5,6)); fig.subplots_adjust(left=.025,right=.66,bottom=.08,top=.93)
    ax.set(xlim=(-.5,10.5),ylim=(-.5,7.1),aspect='equal'); ax.axis('off')
    for cx,title in [(2.3,'1. Create a vacancy'),(7.8,'2. Fill the vacancy')]:
        cy=3.2
        for r in [.65,1.35,2.05]: ax.add_patch(Circle((cx,cy),r,fill=False,color=BLUE,lw=2.2))
        ax.plot(cx,cy,'o',color=RED,ms=9)
        ax.plot(cx-.65,cy,'o',color=BLUE,ms=8)
        ax.plot(cx,cy+.65,'o',mfc='white',mec=RED,mew=2,ms=10)
        ax.text(cx,6.35,title,ha='center',fontsize=17)
        for r,label in [( .65,'K'),(1.35,'L'),(2.05,'M')]: ax.text(cx+r+.05,cy-.25,label,color=BLUE,fontsize=16)
    arrow(ax,(.05,5.8),(2.3,3.85),GRAY); ax.text(.1,5.95,'Incident electron',ha='left',fontsize=16)
    arrow(ax,(2.3,3.85),(3.85,5.45),RED); ax.text(3.85,5.65,'Ejected',ha='center',color=RED)
    ax.plot(7.8,4.55,'o',color=BLUE,ms=8); arrow(ax,(7.8,4.45),(7.8,3.95),BLUE)
    t=np.linspace(0,1,200); ax.plot(8.05+2*t,4.05+1.35*t+.12*np.sin(12*np.pi*t),color=GREEN,lw=2.2)
    arrow(ax,(9.8,5.23),(10.1,5.43),GREEN); ax.text(9.1,5.8,r'$K_\alpha$ photon',ha='center',color=GREEN)
    ax.text(5,-.25,'Selected electrons only; shell radii are schematic.',ha='center',color=GRAY,fontsize=14)
    fig.text(.832,.965,'Characteristic X-ray\nproduction',ha='center',va='top',fontsize=17)
    panel(fig,.57,.28,'Ionization','An incident electron\nremoves a K-shell\nelectron.')
    panel(fig,.22,.28,'Radiative transition',r'$L\rightarrow K$'+'\n'+r'$E_\gamma=E_L-E_K$')
    fig.text(.832,.12,'One possible\nradiative pathway.',ha='center',color=GRAY,fontsize=14)
    save(fig,'F08-xray-vacancy',out)
def transitions(out=OUT):
    fig,ax=plt.subplots(figsize=(11.5,6)); fig.subplots_adjust(left=.07,right=.66,bottom=.12,top=.94)
    ax.set(xlim=(0,7),ylim=(0,5.8)); ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values(): s.set_visible(False)
    arrow(ax,(.3,.4),(.3,5.6)); ax.text(.05,3,'Energy',rotation=90,ha='center',va='center')
    for n,(shell,y) in enumerate(LEVELS.items(),1):
        ax.hlines(y,1.5,6.7,color=BLUE,lw=2.5); ax.text(1.35,y,rf'${shell}\ (n={n})$',ha='right',va='center',color=BLUE)
    for x,(start,end,label,color) in zip([2.3,3.5,4.8,6.0],TRANSITIONS):
        a,b=LEVELS[start],LEVELS[end]; arrow(ax,(x,a),(x,b),color); ax.text(x+.12,(a+b)/2,label,color=color,va='center')
    ax.text(4.1,.25,'Schematic energies; not to scale.',ha='center',color=GRAY,fontsize=14)
    fig.text(.832,.965,'Characteristic X-ray\ntransitions',ha='center',va='top',fontsize=17)
    panel(fig,.60,.25,'K series',r'$K_\alpha:\ L\rightarrow K$'+'\n'+r'$K_\beta:\ M\rightarrow K$')
    panel(fig,.30,.25,'L series',r'$L_\alpha:\ M\rightarrow L$'+'\n'+r'$L_\beta:\ N\rightarrow L$')
    fig.text(.832,.18,r'$E_\gamma=E_{n^\prime}-E_n$',ha='center',fontsize=18)
    fig.text(.832,.075,'Shell approximation;\nenergies depend on\nthe element.',ha='center',color=GRAY,fontsize=14)
    save(fig,'F08-xray-transitions',out)
if __name__=='__main__': vacancy(); transitions()
