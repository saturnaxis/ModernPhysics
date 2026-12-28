"""F06 orbital annotation refinement; reuse the accepted landscape geometry."""
from pathlib import Path
from unittest.mock import patch
from matplotlib.patches import FancyBboxPatch
import generate_bohr_layout as base

OUT = base.OUT.parent / 'bohr-layout-v1.3.06.07.04.01'

def orbital(out=OUT):
    def finish(fig, name, _):
        for text in list(fig.texts):
            text.remove()
        for y in (.62,.37,.12):
            for dx,dy,color,edge in ((.005,-.008,'#d6dce2','none'),(0,0,'#edf3f8','#b8c9d9')):
                fig.add_artist(FancyBboxPatch((.665+dx,y+dy),.29,.22,boxstyle='round,pad=0.008,rounding_size=0.012',transform=fig.transFigure,facecolor=color,edgecolor=edge,linewidth=.8,zorder=0))
        def text(y,s,**kw):
            fig.text(.81,y,s,ha='center',va='center',fontsize=kw.pop('fontsize',16),**kw)
        text(.92,'Bohr model: orbital radii',fontsize=18)
        text(.795,'Allowed orbital radii',color=base.BLUE,weight='medium')
        text(.73,r'$r_n=n^2a_o$')
        text(.665,r'$a_o=0.053\ {\rm nm}$')
        text(.535,'Electron wavelength',color=base.BLUE,weight='medium')
        text(.445,r'$\lambda_n=2\pi n a_o$')
        text(.295,'Particle legend',color=base.BLUE,weight='medium')
        text(.23,'●  Nucleus (+e)',color=base.RED)
        text(.165,'●  Electron (−e)',color=base.BLUE)
        text(.055,'Historical model; orbit radii\nto scale, particles not to scale.',color=base.GRAY,fontsize=14)
        base_save(fig,name,out)
    base_save=base.save
    with patch.object(base,'save',side_effect=finish):
        base.orbital(out)

if __name__=='__main__': orbital()
