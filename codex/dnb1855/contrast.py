import numpy as np,csv,json
from pathlib import Path
from scipy.spatial import cKDTree
from pyproj import Geod
g=Geod(ellps='WGS84');X,Y=94.1292,5.3686
def xy(x,y):return np.stack([(x-X)*110.84,(y-Y)*110.58],axis=-1)
def distance(x,y,l,b):
 a,c=np.broadcast_arrays(x,l);p,q=np.broadcast_arrays(y,b)
 return g.inv(a,p,c,q)[2]/1000.
def robust(v):
 m=np.nanmedian(v,axis=-1)
 return m,1.4826*np.nanmedian(abs(v-m[...,None]),axis=-1)
def score(z,loc):
 m,s=robust(z)
 return (loc-m[...,None])/s[...,None]
def pairs(v,keep,diag):
 V=np.where(np.isfinite(v),v,-np.inf)
 b=np.maximum.reduce([np.roll(V,i,j)for i in (-1,1)for j in (0,1)])
 if diag:
  b=np.maximum.reduce([b]+[np.roll(np.roll(V,i,0),j,1)for i in (-1,1)for j in (-1,1)])
 p=np.minimum(b,V)
 p[~keep]=-np.inf;p[[0,-1]]=-np.inf;p[:,[0,-1]]=-np.inf
 return p
def load(name):
 z=dict(np.load(name));x=z['longitude'].astype(float);y=z['latitude'].astype(float)
 i,j=z['row']-z['org'];r=z['row'][0]
 v=z['DNB_observations'].astype(float)*1e9
 ok=(z['quality_flag']==0)&(z['DNB_quality_flags']==0)&(v>=0)&(v<=4e7)
 d=distance(X,Y,x,y)
 assert d[i,j]-d.min()<1e-7
 return z,x,y,i,j,np.where(ok,v,np.nan),d
def test():
 rng=np.random.default_rng(709)
 a=rng.normal(size=(4096,160));s=rng.normal(size=(4096,7,7))
 idx=np.arange(len(s));k=idx%4;dr=np.array([1,0,-1,0])[k];dc=np.array([0,1,0,-1])[k]
 s[:,3,3]=15;s[idx,3+dr,3+dc]=10
 u=score(a,s.reshape(len(a),-1)).reshape(s.shape)
 assert np.all(u[:,3,3]>5) and np.all(u[idx,3+dr,3+dc]>5)
 assert np.sum(u[:,0,0]>=5)==0
 for j in range(len(s)):
  P=pairs(s[j],np.ones((7,7),bool),False);assert P[3,3]==10
  s[j,3+dr[j],3+dc[j]]=0;s[j,4,4]=10
  assert pairs(s[j],np.ones((7,7),bool),True)[3,3]==10
  assert pairs(s[j],np.ones((7,7),bool),False)[3,3]<5
 print('4096 injections, diagonal and displaced controls')
def analyze(name):
 z,x,y,i,j,v,d=load(name)
 bg=v[(d>=3)&(d<=6)];m,s=robust(bg)
 out={'date':name[:10],'scan':z['row'][0]//16,'flags':z['DNB_quality_flags'][i,j],'geo':z['quality_flag'][i,j],'zen':z['sensor_zenith'][i,j]/100,'n':np.isfinite(bg).sum(),'bg':m,'spread':s,'native':v[i,j]}
 if out['n']>=40 and s>0:
  for rad in [1,2]:
   if not np.isfinite(v[d<=rad]).any():continue
   out['peak'+str(rad)]=(np.nanmax(v[d<=rad])-m)/s
   for diag in [False,True]:
    a=pairs(v,d<=rad,diag);w=a.max()
    out['pair'+str(rad)+('d' if diag else '')]=(w-m)/s if np.isfinite(w)else np.nan
 return {k:round(float(v),7)if isinstance(v,(float,np.floating))else v for k,v in out.items()}
def compare():
 z,x,y,i,j,v,d=load('2014-03-07.npz')
 print('row column start, distance m',z['row'],z['org'],d[i,j]*1000)
 print('QA flags',*[z[k][z['row'][0]//16] for k in ('scan_quality','scan_quality_flags','scan_state_flags','HAM_side')])
 print('members: distance m, radiance, quality, pixel center, detector, geometry')
 for h in [i,i+1]:
  print(round(d[h,j]*1000,3),round(v[h,j],7),z['DNB_quality_flags'][h,j],z['quality_flag'][h,j],x[h,j],y[h,j],(h+z['org'][0])%16,z['sensor_zenith'][h,j]/100,z['sensor_azimuth'][h,j]/100)
 print('member spacing',g.inv(x[i,j],y[i,j],x[i+1,j],y[i+1,j])[2])
 m,s=robust(v[(d>=3)&(d<=6)]);weak=(v[i+1,j]-m)/s
 print('background',m,s,'scores',(v[i,j]-m)/s,weak)
 for a,b in [(2,4),(3,6),(5,10),(10,20)]:
  h=(d>=a)&(d<=b)
  for k in [0,1]:
   for u in [h,h&((np.indices(x.shape)[0]-i-k)%16==0)]:
    if u.sum()<10:continue
    m0,s0=robust(v[u]);print('member',k,a,b,u.sum(),round(m0,5),round(s0,5),round((v[i+k,j]-m0)/s0,4))
 mask=(d>=10)&(d<=55)&np.isfinite(v)
 r,c=np.where(mask);samp=xy(x,y).reshape(-1,2)
 tree=cKDTree(samp);inds=np.arange(x.size).reshape(x.shape)[r,c]
 p4=pairs(v,np.isfinite(v),False);p8=pairs(v,np.isfinite(v),True)
 scores=[]
 for batch in np.array_split(inds,60):
  u=tree.query_ball_point(samp[batch],6.10)
  k=np.array([np.pad(a,(0,max(map(len,u))-len(a)),constant_values=-1)for a in u])
  lo=x.ravel()[batch,None];la=y.ravel()[batch,None]
  t=distance(lo,la,x.ravel()[k],y.ravel()[k]);t[k<0]=999
  ring=(t>=3)&(t<=6);bg=np.where(ring,v.ravel()[k],np.nan);mm,ss=robust(bg)
  inside=t<=1
  vals=[np.max(np.where(inside,a.ravel()[k],-np.inf),1)for a in [np.where(np.isfinite(v),v,-np.inf),p4,p8]]
  scores.append(np.stack([*( (val-mm)/ss for val in vals),np.isfinite(bg).sum(1)],1))
 obs=np.vstack(scores)
 eligible=(obs[:,3]>=40)&np.isfinite(obs[:,:3]).all(1)
 for name,sel in [('all',eligible),('detector',eligible&((r-i)%16==0)),('same column',eligible&(abs(c-j)<=3)),('sparse',eligible&((r-i)%5==0)&((c-j)%5==0))]:
  b=obs[sel];print(name,len(b),'max, >= raw peak or pair, >=3,5,8')
  for q,a in enumerate([v[i,j],v[i+1,j],v[i+1,j]]):
   print(q,round(b[:,q].max(),3),*[int(sum(b[:,q]>=val)) for val in [(a-m)/s,3,5,8]])
if __name__=='__main__':
 test();compare()
 tab=[analyze(k)for k in sorted(json.load(open('files.json')))]
 with open('dates.csv','w')as f:
  w=csv.DictWriter(f,list(dict.fromkeys(k for r in tab for k in r)),lineterminator='\n');w.writeheader();w.writerows(tab)
