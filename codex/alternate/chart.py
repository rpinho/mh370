"""Numeric trajectory comparison. No satellite imagery."""
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
from compare import *
from pyproj import Transformer
ink='#142f42';muted='#53697a';gold='#e5f0f8'
plt.rcParams.update({'font.size':11,'font.family':'DejaVu Sans','text.color':ink,'axes.edgecolor':'#cfdae3','axes.labelcolor':muted,'xtick.color':muted,'ytick.color':muted})
fig=plt.figure(figsize=(12,7),dpi=165)
ax=fig.add_axes([.065,.165,.55,.66]);ax.axis('equal');ax.set_box_aspect(.74);ax.set_aspect('equal',adjustable='box')
fig.text(.06,.927,'One launch point, three ocean reconstructions',fontsize=22,weight='bold')
fig.text(.06,.875,'FD0078  /  8 to 23 March 2014  /  1.2% leeway with the same NCEP R1 winds',fontsize=13)
T=Transformer.from_crs(4326,f'+proj=aeqd +lon_0={p[0,0]} +lat_0={p[0,1]} +datum=WGS84 +units=m',always_xy=True)
def xy(x):
 return np.array(T.transform(*np.array(x).T))*.001
for r in csv.DictReader(open('footprints.csv')):
 pts=np.array([[float(r[a+'_lon']),float(r[a+'_lat'])] for a in ('NW','NE','SE','SW')])
 u,v=xy(pts)
 ax.fill(u,v,color=gold,ec='#78a3c3',lw=1.0,zorder=1)
 ax.text(u.min(),v.max()+5,'PHR'+r['scene'],color='#406a88',size=9)
ax.scatter(*xy(m.coords[ix]),marker='x',s=130,lw=2,c=ink,zorder=5)
colors=['#15779a','#bf482e','#7357a9']
fig.text(.64,.745,'Distance to PHR4 object 19',weight='bold',size=14)
for k,((name,cur),color) in enumerate(zip(model.items(),colors)):
 m.c=cur;m.w=winds['R1']
 t,q=m.run(pos[[1]],wind[[1]],track=True)
 pts=xy(q[:,0,:]);ax.plot(*pts,lw=2.2,c=color,zorder=2)
 ax.scatter(*pts[:,-1],s=49,c=color,ec='white',lw=1.1,zorder=3)
 err=m.dist(q[-1],m.coords[ix])[0]
 y=.645-.085*k
 fig.text(.64,y,name,weight='bold',color=color,size=13)
 fig.text(.92,y,f'{err:,.2f} km',ha='right',color=color,size=14,weight='bold')
fig.text(.64,.345,'The satellite image shows a possible\nhuman-made object. Its origin is unknown.\nThe three paths use different current\nfields and the same drift calculation.',color=muted,size=11.4,linespacing=1.45,va='top')
ax.scatter([0],[0],s=64,marker='o',c=ink,ec='white',zorder=6)
ax.annotate('FD0078',(0,0),(28,28),fontsize=10,weight='bold',arrowprops={'arrowstyle':'-','color':ink})
ax.set_xlim(-192,110);ax.set_ylim(-110,161);ax.set_axisbelow(True);ax.grid(c='#eaf0f5')
ax.set_xlabel('East of start (km)');ax.set_ylabel('North of start (km)');ax.tick_params(length=0,pad=6)
fig.text(.06,.044,'Sources  ·  HYCOM GOFS 3.1, CSIRO Bluelink, NOAA, Geoscience Australia. Shaded outlines estimate the four image footprints.',size=9.7,color=muted)
fig.savefig('comparison.png')
