import json,csv,numpy as np
from pathlib import Path
from scipy.spatial import cKDTree
from pyproj import Geod
G=Geod(ellps='WGS84')
c=json.load(open('centers.json'));X,Y=c['x'][0],c['y'][0];d0='2014-03-07.npz'
def xy(x,y):return np.stack([(x-X)*110.84,(y-Y)*110.58],axis=-1)
def km(x,y,l,b):
 x,y,l,b=np.broadcast_arrays(x,y,l,b)
 return G.inv(x,y,l,b)[2]*.001
def prep(f):
 z=dict(np.load(f));img='I04'in z;det=32 if img else 16
 labels=['I04','I05'] if img else ['M12','M13','M15','M16']
 radii=[.5,1] if img else [1,2]
 x,y=[z[k].astype(float)for k in ['longitude','latitude']]
 ii,jj=np.indices(x.shape);rows=ii+z['origin'][0];sc=rows//det
 ok=(z['quality_flag']==0)&np.isin(z['land_water_mask'],[0,6,7])&(z['scan_quality'][sc]==0)
 for b in labels:ok&=(z[b+'_q']==0)&np.isfinite(z[b])
 v=np.stack([z[b].astype(float)for b in labels],-1)
 v=np.concatenate([v,(v[...,-2]-v[...,-1] if img else v[...,1]-v[...,2])[...,None]],-1)
 return z,x,y,rows,sc,ok,v,labels+['diff'],radii
def measure(vals,r,radius):
 inner=vals[r<=radius];bg=vals[(r>=3)&(r<=6)]
 if len(inner)==0 or len(bg)<40:return None
 m=np.median(bg,0)
 return np.stack([inner.max(0)-m,m-inner.min(0)])
def test():
 rng=np.random.default_rng(31472);s=[]
 for i in range(4096):
  v=rng.normal(0,.5,(140,2));r=rng.uniform(3,6,len(v));r[:4]=.1
  v[1]+=10;v[2]-=10
  t=measure(v,r,1)
  assert (t>6).all()
  w=np.roll(v,10,axis=0)
  assert (measure(w,r,1)<6).all()
  s.append((measure(v[rng.permutation(len(r))],r,1)>6).any())
 assert measure(v,r+1,1)is None
 print('4096 planted hot and cold, zero displaced detections, shuffles recovering a planted point',sum(s))
def main():
 test()
 rng=np.random.default_rng(19155);dist=np.sqrt(rng.uniform(100,55**2,4096))
 xx,yy=G.fwd(np.full(len(dist),X),np.full(len(dist),Y),rng.uniform(-180,180,len(dist)),dist*1e3)[:2]
 assert np.allclose(km(X,Y,xx,yy),dist)
 out=[];cmp={}
 for path in [Path(d0)]+sorted(set(Path('.').glob('*.npz'))-{Path(d0)}):
  z,x,y,rows,sc,ok,v,labels,radii=prep(path)
  for cid,(cx,cy) in enumerate(zip(c['x'],c['y'])):
   d=km(cx,cy,x,y);a=np.unravel_index(d.argmin(),x.shape)
   if path.name==d0:
    assert ok[a] and sc[a]==54 and abs(z['ev_mid_time'][sc[a]]-c['time'])<.00001
    det=32 if 'I04'in z else 16
    print('sample',cid,*(a+z['origin']),round(d[a]*1000,2),'m','scan',sc[a],'zen,az',z['sensor_zenith'][a]/100,z['sensor_azimuth'][a]/100,'HAM',z['HAM_side'][sc[a]])
    print(*labels);print('absolute',np.round(v[a],4))
    for k,b in [('annulus',(d>=3)&(d<=6)),('same-detector',(rows%det==rows[a]%det)&(d>=3)&(d<=12)),('row',(rows==rows[a])&(d>=3)&(d<=12)),('column',(np.indices(x.shape)[1]==a[1])&(d>=3)&(d<=12))]:
     print(k,(ok&b).sum(),np.round(v[a]-np.median(v[ok&b],axis=0),4))
   for radius in radii:
    w=measure(v[ok],d[ok],radius)
    if w is None:continue
    key=cid,radius
    cmp.setdefault(key,[]).append(w)
    out.append([path.stem,cid,radius,z['sensor_zenith'][a]/100,np.sum(ok&(d<=radius)),np.sum(ok&(d>=3)&(d<=6)),*np.round(w.ravel(),6)])
  if path.name!=d0:continue
  tree=cKDTree(xy(x[ok],y[ok]));indices=tree.query_ball_point(xy(xx,yy),6.1)
  x1,y1,v1=x[ok],y[ok],v[ok];ref={r:[]for r in radii}
  for u,h,q in zip(xx,yy,indices):
   r=km(u,h,x1[q],y1[q])
   for radius in radii:
    w=measure(v1[q],r,radius)
    if w is not None:ref[radius].append(w)
 for key,data in cmp.items():
  print('target',*key,'hot/cold, K',np.round(data[0],4))
  for k,t in [('local',np.array(ref[key[1]])),('other nights',np.array(data[1:]))]:
   print(k,len(t),'as extreme or more',np.sum(t>=data[0],0))
 with open('observations.csv','w')as f:
  q=csv.writer(f,lineterminator='\n');q.writerow(['date','center','radius','zen','core','background']+[a+'_'+b for a in ['hot','cold']for b in labels]);q.writerows(out)
if __name__=='__main__':main()
