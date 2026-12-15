import csv,numpy as np,os
from pathlib import Path
from pyproj import Geod,Transformer
G=Geod(ellps='WGS84')
tr=Transformer.from_crs(3857,4326,always_xy=True)
base=Path(os.environ['MH_ROOT'])
rows=list(csv.DictReader(open('points.csv')))
assert len(rows)==324
lon,lat=np.array([[float(q[k])for k in ('lon','lat')]for q in rows]).T
x=6378137*np.radians(lon);y=6378137*np.arcsinh(np.tan(np.radians(lat)))
rng=np.random.default_rng(13285)
for name in ['depth','back']:
 a=np.load(name+'.npz')
 w=int(a['w']);step=float(a['step'])
 full=np.unpackbits(a['ok'],axis=-1,count=2*w+1).astype(bool)
 X,Y=a['X'],a['Y'];d=np.arange(-w,w+1)*step
 assert abs(x-X).max()<step*.501 and abs(y-Y).max()<step*.501
 A,B=rng.uniform([-.5,-.5],[.5,.5],(4096,2)).T
 assert ((np.floor(A+.5)==0)&(np.floor(B+.5)==0)).all()
 assert ((np.floor(A+1.5)!=0)&(np.floor(B-.5)!=0)).all()
 q=np.zeros((4096,13,13),dtype='u1')
 i,j=rng.integers(0,13,(2,4096));q[np.arange(len(q)),i,j]=1
 Q=np.unpackbits(np.packbits(q,axis=-1),axis=-1,count=13)
 assert np.array_equal(Q,q) and not (q*np.roll(Q,1,axis=1)).any()
 print('4096 injections and displacements',name)
 for n,r in enumerate(rows):
  if full[n,w,w]:gap=0
  elif not full[n].any():gap=9999
  else:
   v,u=np.where(full[n])
   xx,yy=tr.transform(X[n]+d[u],Y[n]-d[v])
   gap=G.inv(np.full_like(xx,lon[n]),np.full_like(yy,lat[n]),xx,yy)[2].min()
  assert (w-.5)*step*.77>1000
  r[name]=int(full[n,w,w]);r[name+'1km']=int(gap<=1000)
out={(int(r['i']),int(r['duration'])):r for r in rows}
old=list(csv.DictReader(open(base/'warmturn/mapped.csv')))
for k in [206,207,416,417]:
 u=old[k];t=out[int(u['i']),int(u['duration'])]
 assert all(t[q]==u[q]for q in ['lon','lat','h' if 'h'in u else 'time'])
 assert t['back1km']==0
 assert t['depth']==int(k in [206,416])
print('4 anchors verified')
for mode in [90,100]:
 R=[r for r in rows if int(r['duration'])==mode];assert len(R)==133
 for key in ['display','depth','depth1km','back','back1km']:
  print(mode,key,'empty',sum(int(r[key])==0 for r in R))
 gone=[r for r in R if not int(r['display']) and not r['depth1km'] and not r['back1km']]
 print('absent all center display & both Phase 1 disks',len(gone))
for i in [0,132]:
 for key in ['display','depth','depth1km','back','back1km']:
  print(i,key,[j for j in range(80,111)if not int(out[i,j][key])])
 print('all empty',[j for j in range(80,111) if not any(int(out[i,j][key])for key in ['display','display_1km','depth1km','back1km'])])
def sep(r,t):
 return G.inv(float(r['lon']),float(r['lat']),float(t['lon']),float(t['lat']))[2]
print('paired m',np.round([sep(out[0,j],out[132,j])for j in [90,100]],3))
print('1 s m',np.round([sep(out[i,j],out[i,j+1])for i in [0,132]for j in [90,100]],3))
with open('cells.csv','w')as f:
 w=csv.DictWriter(f,list(rows[0]));w.writeheader();w.writerows(rows)
