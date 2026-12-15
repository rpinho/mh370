"""Draw only numeric observations and estimated boundaries."""
import csv,json,matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.lines import Line2D
import numpy as np
from pyproj import Transformer
from pathlib import Path
rc=matplotlib.rcParams
rc.update({'font.family':'DejaVu Sans','font.size':10,'axes.edgecolor':'#c3d1d5','text.color':'#162b39','xtick.color':'#435560','ytick.color':'#435560','axes.labelcolor':'#435560'})
data=list(csv.DictReader(open('objects.csv')))
poly=json.load(open('footprints.geojson'))['features']
ink='#162b39'; blue='#219181'; rust='#bb4722'; gray='#6f8292'
fig=plt.figure(figsize=(12,7.15),dpi=170)
fig.text(.057,.933,'What the four Pléiades scenes captured',size=21,weight='bold')
fig.text(.057,.881,'23 March 2014, about 04:00 UTC  /  70 visual detections  /  No verified aircraft parts',size=12)
def draw(ax,lon,lat,ids,labels=False):
 tr=Transformer.from_crs(4326,f'+proj=aeqd +lon_0={lon} +lat_0={lat} +datum=WGS84 +units=m',always_xy=True)
 def xy(lons,lats):return np.array(tr.transform(lons,lats))*.001
 ax.set_aspect('equal');ax.grid(color='#e3ecef',lw=.6,zorder=0)
 for k in ids:
  p=np.array(poly[k-1]['geometry']['coordinates'][0])
  x,y=xy(*p.T)
  ax.fill(x,y,facecolor='#f1f6f8',edgecolor='#496980',lw=1.25,zorder=1)
  if labels:ax.text(np.mean(x[:-1]),max(y)+1.9,'PHR'+str(k),ha='center',va='bottom',weight='bold')
 for levels,color,shape in [([1,2,3],gray,'o'),([4],blue,'s'),([5],rust,'D')]:
  rr=[r for r in data if int(r['scene']) in ids and int(r['origin']) in levels]
  if not rr:continue
  a,b=xy([float(r['lon']) for r in rr],[float(r['lat']) for r in rr])
  ax.scatter(a,b,c=color,marker=shape,s=(23 if labels else 42),edgecolors='white',linewidths=.55,zorder=4)
 ax.tick_params(length=0,labelsize=9,pad=5)
 return xy
a=fig.add_axes([.05,.166,.435,.625]);b=fig.add_axes([.523,.166,.435,.625])
draw(a,90.90,-34.90,[1,2,3,4],True)
a.set_xlim(-56,56);a.set_ylim(-60,64);a.set_title('All four scenes',loc='left',fontsize=12,weight='bold',pad=11)
xy=draw(b,91.32616,-34.522897,[4])
b.set_xlim(-10.8,10.8);b.set_ylim(-13.8,13.8);b.set_title('PHR4   /   36 detections',loc='left',fontsize=12,weight='bold',pad=11)
b.annotate('4 grade 5 returns\nwithin 252 m',xy=xy(91.355,-34.4524),xytext=(-6.3,9.5),arrowprops=dict(arrowstyle='->',lw=1.1,color=rust,shrinkB=6),size=10,color=rust,weight='bold',zorder=7)
for ax in (a,b):
 ax.set_xlabel('East (km)');ax.set_ylabel('North (km)')
fig.legend(handles=[Line2D([],[],marker=m,color=c,ls='',label=t,markersize=7) for c,m,t in [(rust,'D','5 · Probably human-made (12)'),(blue,'s','4 · Possibly human-made (27)'),(gray,'o','1–3 · Uncertain or likely natural (31)')]],loc='lower center',bbox_to_anchor=(.5,.040),ncol=3,frameon=False,fontsize=10)
fig.text(.5,.019,'Source  ·  Geoscience Australia, Record 2017/13, Tables 1–4. Outlines estimated from Figs. 5–8. Each panel uses a local origin.',ha='center',color='#455968',size=9)
fig.savefig('scenes.png')
