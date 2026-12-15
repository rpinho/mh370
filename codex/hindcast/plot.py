import os
os.environ.setdefault("MPLCONFIGDIR",str(__import__('pathlib').Path('mpl').resolve()))
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
from controls import *
from challenge import other, model
from matplotlib.patches import Polygon as PolygonPatch
ink='#122d3c';slate='#496472';teal='#007368';orange='#b8491a';bg='#fcfcf9'
mpl.rcParams.update({'font.size':10,'font.family':'DejaVu Sans','text.color':ink,'axes.labelcolor':slate,'axes.edgecolor':'#d0dcd9','ytick.color':slate,'xtick.color':slate,'xtick.major.size':0,'ytick.major.size':0})
fig=plt.figure(figsize=(12.8,7.5),facecolor=bg)
ax=fig.add_axes([.055,.194,.495,.55]);a=fig.add_axes([.624,.192,.33,.55])
fig.text(.055,.934,'MH370    /    INDIAN OCEAN     •     8–23 MARCH 2014',weight='bold',color=teal)
fig.text(.055,.855,'A close drift match depends on the wind record',weight='bold',size=23)
fig.text(.055,.805,'The same ocean currents carry a model particle from sonar contact FD0078 toward a French satellite scene.',size=12,color=slate)
ax.set_aspect(1/np.cos(np.deg2rad(35)))
a.set_aspect('equal')
for h in (ax,a):
 h.set_facecolor('#f1f6f5');h.grid(alpha=.3,c='#a6b9bd');h.set_axisbelow(True);h.tick_params(pad=5)
def poly(r):
 return np.array([[float(r[k+'_lon']),float(r[k+'_lat'])] for k in ('NW','NE','SE','SW')])
for n,r in enumerate(frames):
 ax.add_patch(PolygonPatch(poly(r),fc='#dae5e2',ec=slate,lw=1))
 ax.text(*poly(r)[0]+[0,.025],f'Image {n+1}',fontsize=9,color=slate)
ax.scatter(*coords.T,c=slate,s=5,alpha=.65)
ax.set(xlim=(90.10,92.81),ylim=(-35.76,-34.24))
ax.set_xticks([90.5,91,91.5,92,92.5]);ax.set_yticks([-35.5,-35,-34.5])
ax.xaxis.set_major_formatter(FuncFormatter(lambda x,p:f'{x:g}°E'))
ax.yaxis.set_major_formatter(FuncFormatter(lambda x,p:f'{-x:g}°S'))
target=coords[[r['id'] for r in obs].index('PHR4_19')]
def local(xy):
 az,_,d=G.inv(*np.broadcast_arrays(*target,*xy.T))
 return np.column_stack((d*np.sin(np.deg2rad(az)),d*np.cos(np.deg2rad(az))))/1000
a.add_patch(PolygonPatch(local(poly(frames[3])),fc='#deebe7',ec=slate,lw=1,zorder=1))
a.scatter(*local(coords[(sc==4)&(level!=5)]).T,s=20,c='#9aafaf',lw=0,zorder=2)
a.scatter(*local(coords[(sc==4)&(level==5)]).T,s=29,c=ink,lw=0,zorder=3)
a.set(xlim=(-9,10),ylim=(-11,9),xlabel='Kilometres east of object 19',ylabel='Kilometres north')
a.set_yticks([-10,-5,0,5]);a.set_xticks([-5,0,5,10])
a.annotate('Object 19',xy=(0,0),xytext=(-6,2.5),color=ink,arrowprops={'arrowstyle':'-','color':ink},weight='bold')
p=np.array([[float(ct[0][k]) for k in ['lon','lat']]])
model.file=other
for label,col,wind,offset in [('R1',teal,model.w,(1.1,-2.3)),('R2',orange,model.make()[1],(-6.3,-7.4))]:
 model.w=wind
 t,track=run(p,np.array([.012]),track=True)
 r=track[:,0];u=local(r)
 ax.plot(*r.T,color=col,lw=2);ax.scatter(*r[-1],s=35,c=col,zorder=5)
 a.plot(*u.T,c=col,lw=2,zorder=4);a.scatter(*u[-1],s=67,c=col,ec='white',lw=1.2,zorder=5)
 a.annotate(f'{label}   {dist(r[-1],target):.2f} km',xy=u[-1],xytext=offset,color=col,arrowprops={'arrowstyle':'-','color':col},weight='bold')
ax.scatter(*p[0],color=ink,s=45,zorder=7)
ax.text(92.24,-35.666,'FD0078',weight='bold',ha='center')
fig.text(.055,.073,'R1   NCEP/NCAR',weight='bold',color=teal)
fig.text(.205,.073,'R2   NCEP/DOE',weight='bold',color=orange)
fig.text(.35,.073,'HYCOM surface currents + 1.2% of 10 m wind speed   •   Satellite image boundaries are approximate.',color=slate)
fig.text(.055,.034,'Dots mark published observations. Dark dots in Image 4 were graded probably human-made. None has been linked to the aircraft.',color=slate)
fig.savefig('drift.png',dpi=175)
fig.savefig('small.png',dpi=85)
