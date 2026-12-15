from index import *
import pyproj,os,csv,hashlib
from scipy.ndimage import distance_transform_edt
from pathlib import Path
os.environ.setdefault('MPLCONFIGDIR',str(Path('mpl').resolve()))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
g=pyproj.Geod(ellps='WGS84')
for i in range(4):
 z=np.load(f'native{i}.npz')['z']
 print(i,hashlib.sha256(z.tobytes()).hexdigest())
 if i!=1:assert z.max()==z.min()==(256 if i==2 else 0)
t=np.load('native1.npz');z,x,y=t['z'],t['x'],t['y']
dx,dy=x[1]-x[0],y[0]-y[1]
ew=g.inv(x[0],-34.81,x[1],-34.81)[2];ns=g.inv(92.7,-34.81,92.7,-34.81+dy)[2]
D=distance_transform_edt(z==0,sampling=(ns,ew))
valid=np.minimum(np.arange(len(x)),np.arange(len(x))[::-1])*ew
vert=np.minimum(np.arange(len(y)),np.arange(len(y))[::-1])*ns
lower=np.minimum(np.minimum(valid[None,:],vert[:,None]),D)
print('max circle lower bound',lower.max(),x[np.unravel_index(lower.argmax(),z.shape)[1]],y[np.unravel_index(lower.argmax(),z.shape)[0]])
dist=[]
m,n=np.nonzero(z)
for name,(a,b) in coords.items():
 i,j=np.argmin(abs(y-b)),np.argmin(abs(x-a))
 assert not z[i,j]
 tile=z[i//512*512:i//512*512+512,j//512*512:j//512*512+512]
 d=g.inv(np.full(m.shape,a),np.full(m.shape,b),x[n],y[m])[2]
 k=d.argmin()
 edge=min(g.inv(a,b,v,b)[2] for v in [x.min(),x.max()])
 edge=min(edge,min(g.inv(a,b,a,v)[2] for v in [y.min(),y.max()]))
 assert edge>2500
 print(name,'tile',np.count_nonzero(tile),len(np.unique(tile)),np.std(tile[tile>0]) if tile.max()>0 else None)
 dist.append([name,a,b,int(z[i,j]),np.count_nonzero(tile),round(d.min(),2),round(x[n[k]],7),round(y[m[k]],7)]+[(d<=r).sum() for r in (500,750,1000,1500,2000,2500)])
with open('native.csv','w') as f:
 w=csv.writer(f);w.writerow(['site','lon','lat','center','tile_nonzero','nearest_m','nearest_lon','nearest_lat','n500','n750','n1000','n1500','n2000','n2500']);w.writerows(dist)
fig=plt.figure(figsize=(11,8),dpi=160,facecolor='white')
fig.text(.067,.94,'MH370   /   The northern gap at 5 m resolution',fontsize=20,weight='bold',color='#163548')
fig.text(.067,.905,'Dark blue marks missing Deep Tow imagery. The dashed rectangle is the native tile containing B.',fontsize=11)
ax=fig.add_axes([.075,.145,.61,.705])
cm=plt.get_cmap('gray').copy();cm.set_bad('#073a50')
ax.imshow(np.ma.masked_equal(z,0),interpolation='nearest',extent=(x[0]-dx/2,x[-1]+dx/2,y[-1]-dy/2,y[0]+dy/2),vmin=0,vmax=255,cmap=cm,aspect=1.22)
ax.set_xlim(92.665,92.736);ax.set_ylim(-34.840,-34.789)
ax.xaxis.set_major_formatter(FuncFormatter(lambda n,p:f'{n:.2f}°E'))
ax.yaxis.set_major_formatter(FuncFormatter(lambda n,p:f'{abs(n):.2f}°S'))
ax.tick_params(length=0,pad=5,labelsize=9)
for key,a,b,_,_,d,nx,ny,*other in dist:
 ax.scatter(a,b,color='#ffa53b',s=42,zorder=5,edgecolor='white')
 ax.text(a+.001,b+.001,key,weight='bold',fontsize=12,color='white')
 ax.plot([a,nx],[b,ny],color='#ffa53b',lw=1.8)
 if key=='B':
  i,j=np.argmin(abs(y-b))//512*512,np.argmin(abs(x-a))//512*512
  ax.add_patch(plt.Rectangle((x[j]-dx/2,y[i]+dy/2),dx*512,-dy*512,fill=False,ls='--',ec='#82dfdf',lw=1.7))
ax.plot([92.716,92.716+dx*1000/ew],[-34.837]*2,lw=3,color='black')
ax.text(92.7215,-34.835,'1 km',ha='center',color='black',weight='bold')
for label,value,y0 in [('A','2,001 m',.78),('B','974 m',.60)]:
 fig.text(.72,y0,label+'   /   '+value,fontsize=17,color='#113548',weight='bold')
 fig.text(.72,y0-.039,'to the nearest visible pixel',fontsize=10)
fig.text(.72,.43,'B’s tile contains sonar\nimagery in 26% of its pixels.\nThe point itself falls inside\nthe blank part of the tile.',fontsize=11,linespacing=1.45)
fig.text(.72,.245,'Actual later AUV coverage\nremains uncertain. Neither\npoint identifies wreckage.',fontsize=11,linespacing=1.45)
fig.text(.068,.065,'Source: Governments of Australia, Malaysia and the People’s Republic of China, 2018. MH370 Phase 2 data. CC BY 4.0.',fontsize=9,color='#364b5a')
fig.savefig('north.png')
