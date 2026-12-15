"""Render survey support and three local examples. All distances approximate on panels."""
from compare import *
os.environ['MPLCONFIGDIR']=str(Path('mpl').resolve())
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.colors import ListedColormap
from matplotlib.patches import Rectangle,Circle
blue='#215874';turq='#80d0c8';blank='#f0eee8';ink='#142e45';red='#bd394d';yellow='#eba52f';light='#f6f9fc'
def draw():
 X,Y,aa,img=grids();p=points()
 fig=plt.figure(figsize=(12,7.2),facecolor='white')
 f=fig.add_gridspec(1,2,left=.068,right=.95,top=.84,bottom=.15,width_ratios=[1.12,1],wspace=.23)
 ax=fig.add_subplot(f[0])
 sx=geo.inv(cx,cy,cx+.1,cy)[2]/100;sy=geo.inv(cx,cy,cx,cy+.1)[2]/100
 def xy(a,b):return ((a-cx)*sx,(b-cy)*sy)
 ext=abs(X[None,:]-cx)<span(Y,40)[:,None]
 im=np.where(ext,np.where((img&10)!=0,2,np.where(img>0,1,0)),3).astype('uint8')
 ax.imshow(im[::4,::4],extent=((X[0]-cx)*sx,(X[-1]-cx)*sx,(Y[-1]-cy)*sy,(Y[0]-cy)*sy),cmap=ListedColormap([blank,turq,blue,'white']),interpolation='nearest',origin='upper')
 for r in [10,40]:
  t=np.linspace(0,360,600)
  x,y,_=geo.fwd(np.full_like(t,cx),np.full_like(t,cy),t,np.full_like(t,r*1852.))
  ax.plot(*xy(x,y),color=ink,lw=.8,ls=':' if r==10 else '-')
  ax.text(0,r*1.852-3,f'{r} NM',ha='center',va='center',fontsize=8,color=ink,bbox=dict(facecolor='white',edgecolor='none',pad=1.5))
 for r in p:
  x,y=xy(r['lon'],r['lat']);k=r['kind']
  if k in ['new','LPD','shadow']:
   ax.scatter(x,y,s=25 if k=='new' else 15,c=red if k=='new' else yellow,marker='o' if k=='new' else 's',ec='white',lw=.55,zorder=9)
 for x,y,t in [(94.66,-33.38,'Core cell'),(94.802217,-33.692871,'GP-038')]:
  i,j=xy(x,y)
  if x==94.66:
   ax.add_patch(Rectangle((i-.02*sx,j-.02*sy),.04*sx,.04*sy,ec=ink,fc='none',lw=1.4))
   ax.annotate(t,xy=(i,j),xytext=(-63,6),fontsize=9,color=ink,ha='center',arrowprops=dict(arrowstyle='-',lw=.8,color=ink))
  else:
   ax.scatter(i,j,s=22,c=ink,ec='white',lw=.6,zorder=9)
   ax.annotate(t,xy=(i,j),xytext=(-42,-70),fontsize=9,color=ink,ha='center',arrowprops=dict(arrowstyle='-',lw=.8,color=ink))
 ax.set_xlim(-76,76);ax.set_ylim(-76,76)
 ax.spines[:].set_visible(False);ax.tick_params(labelsize=8,length=0)
 ax.set_ylabel('North of review centre (km)',fontsize=9);ax.set_xlabel('East of review centre (km)',fontsize=9)
 ax.set_title('Public display across the requested disk',loc='left',weight='bold',color=ink,fontsize=12,pad=9)
 fig.legend(handles=[Line2D([],[],marker='s',ls='',color=c,label=t,ms=8) for c,t in [(blue,'Go Phoenix or Deep Tow'),(turq,'Other display only'),(blank,'No positive display'),(yellow,'Lower detection or shadow')]]+[Line2D([],[],marker='o',ls='',color=red,label='Additional gap')],loc='lower center',ncol=5,frameon=False,bbox_to_anchor=(.5,.016),fontsize=9)
 right=f[1].subgridspec(3,2,width_ratios=[1,1.5],wspace=.11,hspace=.23)
 with np.load('local.npz') as src:
  for j,(id,title,txt) in enumerate([('new5','Additional gap','At a pink symbol, every sample\ninside 100 m is blank. The map\noutline still includes this site.'),('LPD11','Lower detection','At a purple strip, every sample\ninside 100 m is positive. The\nimage hides this quality issue.'),('core','One overlapping core cell','The black rectangle is the cell.\nOnly about 13% has imagery.\nBoth 2018 reconstructions\ninclude the centre.')]):
   a=fig.add_subplot(right[j,0]);b=fig.add_subplot(right[j,1])
   z=src[id];L=(len(z)-1)//2;d=100 if j<2 else 600
   z=z[L-d:L+d+1,L-d:L+d+1];z=np.where((z&10)!=0,2,np.where(z>0,1,0))
   a.imshow(z,vmin=0,vmax=2,extent=(-d*5,d*5,-d*5,d*5),origin='upper',interpolation='nearest',cmap=ListedColormap([blank,turq,blue]))
   if j<2:
    c=red if j==0 else yellow
    a.add_patch(Circle((0,0),100,fc='none',ec=c,lw=1.7))
    a.scatter(0,0,s=17,c=c,marker='o' if j==0 else 's')
   else:a.add_patch(Rectangle((-.02*sx*1000,-.02*sy*1000),.04*sx*1000,.04*sy*1000,ec='black',fc='none',lw=1.4))
   a.axis('off');b.axis('off');b.text(0,.89,title,fontsize=11.5,weight='bold',color=ink);b.text(0,.71,txt,va='top',fontsize=10,linespacing=1.4,color=ink)
   b.text(0,.04,'1 km across' if j<2 else '6 km across',fontsize=9,color='#527280')
 fig.text(.067,.943,'The public map captures the footprint and misses quality warnings',weight='bold',size=16.5,color=ink)
 fig.text(.067,.897,'2022 Geoscience Australia review   /   33.177°S, 95.3°E   /   Symbols estimated from the original report, Figure 3',fontsize=10.5,color='#486677')
 fig.savefig('calibration.png',dpi=160);plt.close(fig)
if __name__=='__main__':draw()
