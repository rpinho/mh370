from test import *
import os
from pathlib import Path
os.environ.setdefault('MPLCONFIGDIR',str(Path('mpl').resolve()))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.lines import Line2D
ink='#102f46';sub='#465e70';edge='#005e97';box='#ae3950'
cmap=LinearSegmentedColormap.from_list('slope',['#f6f3e9','#dbdfb8','#a7c7a3','#72afa4','#398280','#235563','#132e50'])
fig=plt.figure(figsize=(14.4,6.7),facecolor='white')
fig.text(.045,.921,'The northern gap sits on gentler ground than the southeastern sample',weight='bold',size=20,color=ink)
fig.text(.045,.856,'Seafloor slope from hull-mounted sonar    /    Distance from each panel’s center in kilometres    /    North is up',size=12,color=sub)
for panel,(k,name) in enumerate([('A','North    A, B and C'),('W','West    W'),('SE','Southeast    SE')]):
 x,y=sites[k]
 tr=pyproj.Transformer.from_crs(4326,f'+proj=aeqd +lon_0={x} +lat_0={y} +datum=WGS84 +units=m',always_xy=True)
 ax=fig.add_axes([.046+.327*panel,.212,.288,.583])
 ax.set_aspect('equal');ax.set_title(name,loc='left',weight='bold',color=ink,size=12,pad=7)
 lo,la,z,dx,dy,sl,co,active,cov,ms=load(k)
 X,Y=tr.transform(*np.meshgrid(lo,la))
 im=ax.pcolormesh(X/1000,Y/1000,sl,vmin=0,vmax=20,cmap=cmap,shading='auto')
 d=np.load('fine_'+k+'.npz')
 a=d['axis']/1000
 line=nd.gaussian_filter(d['pix'].any(axis=0).astype(float),sigma=3)
 for c,w in [('white',2.2),(edge,1.1)]:
  ax.contour(a,a[::-1],line,levels=[.5],colors=[c],linewidths=w)
 if k=='A':ax.contour(a,a[::-1],d['ms'][2],levels=[.5],colors=[box],linestyles='--',linewidths=1.6)
 for tag in [('A','B','C'),('W',),('SE',)][panel]:
  u,v=np.array(tr.transform(*sites[tag]))/1000
  ax.scatter(u,v,s=39,color=ink,edgecolor='white',linewidth=1,zorder=5)
  off={'A':(-13,6),'B':(1,-14)}.get(tag,(4,5))
  ax.annotate(tag,(u,v),xytext=off,textcoords='offset points',weight='bold',size=11,color=ink,bbox=dict(facecolor='white',edgecolor='none',pad=.7))
 ax.set(xlim=(-12,12),ylim=(-12,12),xticks=[-10,-5,0,5,10],yticks=[-10,-5,0,5,10])
 ax.tick_params(size=2,labelsize=9,colors=sub)
 for spine in ax.spines.values():spine.set_color('#c6d1d5')
bar=fig.colorbar(im,cax=fig.add_axes([.05,.104,.236,.019]),orientation='horizontal',ticks=[0,5,10,15,20])
bar.set_ticklabels(['0°','5°','10°','15°','≥20°'])
bar.outline.set_visible(False);bar.ax.tick_params(labelsize=9,length=0,colors=sub)
fig.legend(handles=[Line2D([0],[0],lw=2,c=edge,label='Visible Phase 2 imagery boundary'),Line2D([0],[0],lw=2,ls='--',c=box,label='GoPhoenix file extent')],loc='center left',bbox_to_anchor=(.339,.10),frameon=False,ncols=2,labelcolor=ink,fontsize=11)
fig.text(.046,.018,'Geoscience Australia  •  MH370 Phase 1 and 2 data  •  Blue boundaries smoothed for display. Later searches are excluded. For research only.',size=9,color=sub)
fig.savefig('terrain.png',dpi=166)
