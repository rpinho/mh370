"""Optional map of empirical examples. Uses matplotlib with no online basemap."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse
from matplotlib.ticker import FuncFormatter
from cohort import *
c1='#006d68'; c2='#ac4b12'; ink='#182e42'; sub='#485d72'
data={'64052':('2007-03-23','2008-09-11',c1),'300234066023030':('2022-10-10','2024-02-04',c2)}
tracks={i:[] for i in data}
for f in (0,80,160):
 for i,t,(lat,lon),s in rows(f'tracks{f}.csv'):
  if i in data and data[i][0]<=t<data[i][1]: tracks[i].append((t,lon,lat))
fig=plt.figure(figsize=(13.5,6.6),facecolor='white')
def add(x,y,w,h,left,right,low,high):
 ax=fig.add_axes([x,y,w,h],facecolor='#f5f8fa')
 ax.set(xlim=(left,right),ylim=(low,high))
 for s in ax.spines.values():s.set_visible(False)
 ax.grid(color='#dce7ec',lw=.7)
 ax.tick_params(length=0,pad=5,colors=sub,labelsize=9)
 ax.xaxis.set_major_formatter(FuncFormatter(lambda x,p:f'{x:g}°E'))
 ax.yaxis.set_major_formatter(FuncFormatter(lambda y,p:f'{-y:g}°S'))
 for i,ls in tracks.items():
  ls.sort()
  ax.plot([p[1] for p in ls],[p[2] for p in ls],color=data[i][2],lw=1.35)
 return ax
fig.text(.05,.92,'One buoy passed two candidate areas on its way toward Réunion',size=21,weight='bold',color=ink)
fig.text(.05,.864,'NOAA surface drifters   /',color=sub,size=12)
fig.text(.24,.864,'64052    Mar 2007 – Sep 2008',color=c1,size=12,weight='bold')
fig.text(.524,.864,'300234066023030    Oct 2022 – Feb 2024',color=c2,size=12,weight='bold')
ax=add(.055,.18,.545,.61,49,105,-40.5,-12.5)
ax.set_xticks([55,65,75,85,95,105]);ax.set_yticks([-40,-35,-30,-25,-20,-15])
ax.add_patch(Ellipse((55.5,-21.1),5.79,5.4,edgecolor=sub,ls='--',facecolor='none'))
ax.scatter([55.5],[-21.1],s=25,c=ink,zorder=4)
ax.text(52,-16,'Réunion',fontsize=11,color=ink,weight='bold')
ax.text(52,-17.9,'300 km radius',fontsize=9,color=sub)
ax.plot([90.35,94,94,90.35,90.35],[-36.7,-36.7,-34,-34,-36.7],lw=1.3,color=ink)
ax.text(89,-38.8,'Detail at right',fontsize=10,color=ink)
ax2=add(.67,.18,.30,.61,90.35,94,-36.7,-34)
ax2.set_xticks([91,92,93]);ax2.set_yticks([-36.5,-36,-35.5,-35,-34.5])
for k,dx,dy,txt in [('W',-.63,-.28,'West'),('SE',.37,-.32,'SE'),('A',.12,.24,'A, B, C')]:
 y,x=sites[k]
 ax2.add_patch(Ellipse((x,y),1.10,.9,edgecolor=sub,facecolor='none',ls='--',lw=1))
 ax2.scatter([x],[y],s=40,c=ink,edgecolor='white',zorder=4)
 ax2.text(x+dx,y+dy,txt,color=ink,fontsize=11,weight='bold',bbox=dict(facecolor='white',edgecolor='none',pad=1))
ax2.text(90.48,-34.2,'50 km radius around W, A and SE',fontsize=10,color=sub)
fig.text(.055,.082,'Only the selected track segments are shown. Neither buoy reached Réunion. These observations come from years other than 2014.',color=ink,size=11)
fig.text(.055,.042,'NOAA Global Drifter Program  ·  Six-hour interpolated positions  ·  doi.org/10.25921/7ntx-z961  ·  Circles use local degree scales.',color=sub,size=9)
fig.savefig('tracks.png',dpi=150)
