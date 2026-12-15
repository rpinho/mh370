"""Two spatial scales for the post-signal sensitivity experiment."""
import os
from pathlib import Path
os.environ.setdefault('MPLCONFIGDIR',str(Path('mpl').resolve()))
import numpy as np,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import pyproj
from matplotlib.lines import Line2D
b=np.genfromtxt('branches.csv',delimiter=',',names=True)
e=np.genfromtxt('endpoints.csv',delimiter=',',names=True)
ref=e[e['delta_s']==0][0]
proj=pyproj.Transformer.from_crs(4326,'+proj=aeqd +lat_0=-34.81045 +lon_0=92.69278 +ellps=WGS84 +units=km',always_xy=True)
def xy(z):return proj.transform(z['lon'],z['lat'])
ink='#102e44';teal='#007f80';slate='#637e91';rust='#c65320'
fig=plt.figure(figsize=(13.4,8.6),dpi=140)
fig.text(.058,.944,'MH370    /    FLIGHT MODEL                                         CONDITIONAL SIMULATIONS',fontsize=10,weight='bold',color=teal)
fig.text(.055,.878,'Same satellite signals, endpoints 124 km apart',size=24,color=ink,weight='bold')
fig.text(.057,.833,'All five paths share the same history through the final signal. Only the time spent at a 30° bank changes.',size=12,color=ink)
ax=fig.add_axes([.065,.163,.46,.60])
ax.set_xlim(-16,93);ax.set_ylim(-68,84)
ax.set_aspect('equal',adjustable='box')
ax.set_facecolor('#f1f6f7')
for h in np.unique(b['hold_s']):
 r=b[b['hold_s']==h]
 x,y=xy(r)
 center=abs(h-ref['hold_s'])<1e-5
 c=rust if center else teal
 ax.plot(x,y,color=c,lw=2.3 if center else 1.65,zorder=3 if center else 1)
 ax.plot(x[-1],y[-1],'o',color=c,ms=5,zorder=5)
 s='38.7 s   A' if center else f'{h:.0f} s'
 ax.annotate(s,(x[-1],y[-1]),xytext=(5,6 if h==80 else -15),textcoords='offset points',fontsize=10,weight='bold',color=c,zorder=7)
k=np.argmin(abs(b['time_s']-8.027));x,y=xy(b[k])
ax.plot(x,y,'o',color=ink,ms=6,zorder=6)
ax.annotate('Final signal',(x,y),xytext=(20,15),textcoords='offset points',ha='right',color=ink,size=11,weight='bold')
ax.set_xlabel('Kilometres east of A',size=10,color=ink);ax.set_ylabel('Kilometres north of A',size=10,color=ink)
ax.set_title('Five model paths',loc='left',size=13,color=ink,weight='bold',pad=10)
right=fig.add_axes([.52,.39,.415,.369])
right.set_title('Near the path fitted to A',loc='left',size=13,color=ink,weight='bold',pad=10)
opt=e[np.abs(e['delta_s'])<=5.001]
right.plot(opt['delta_s'],opt['offset_km'],lw=2.25,color=rust)
right.set_xlim(-5.4,5.4);right.set_ylim(-.55,11);right.set_xticks([-5,-3,-1,0,1,3,5]);right.set_yticks([0,2,4,6,8,10])
right.set_xlabel('Change in bank duration (seconds)',size=10,color=ink);right.set_ylabel('Distance from A (km)',size=10,color=ink)
for change in [-5,-1,0,1,5]:
 r=e[e['delta_s']==change][0]
 right.plot(change,r['offset_km'],'o',color=rust,ms=5)
 if change>0:right.annotate(f"{r['offset_km']:.1f} km",(change,r['offset_km']),xytext=(-7 if change==5 else 10,1),textcoords='offset points',ha='right' if change==5 else 'left',size=10,weight='bold',color=rust)
for a in [ax,right]:
 a.set_axisbelow(True);a.grid(color='#dfe8ec',lw=.6)
 for sp in a.spines.values():sp.set_visible(False)
 a.tick_params(length=0,pad=5,labelsize=9,labelcolor=slate)
fig.text(.52,.272,'One second moves the endpoint about 1.9 km.',size=13,color=ink,weight='bold')
fig.text(.52,.236,'A is a gap in the published sonar imagery. It was chosen',size=11,color=ink)
fig.text(.52,.208,'before fitting the turn. The satellite data cannot tell us',size=11,color=ink)
fig.text(.52,.180,'whether the aircraft recovered or turned at all.',size=11,color=ink)
fig.text(.056,.060,'Assumptions    Zero thrust, no wind, recovery into a steady glide. This tests sensitivity within one model. No aircraft contact identified.',size=10,color=slate)
fig.text(.056,.032,'Data    Public MH370 communications log, Inmarsat geometry and an illustrative flight model. Distances are relative to 34.81045°S, 92.69278°E.',size=9,color=slate)
plt.savefig('branches.png')
