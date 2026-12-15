import numpy as np,csv
from scipy.spatial import cKDTree
from scipy.ndimage import maximum_filter
from pyproj import Geod
from pathlib import Path
G=Geod(ellps='WGS84')
f=np.load('sites.npz')
day,kid,u,v,moon,zen,scan,mirror,mask,delta=f['meta'].T
A=f['A'].astype(float)*1e9
Y,X=f['geo'].astype(float).transpose(1,0,2,3)
x=f['x'];y=f['y'];labels=f['names']
rng=np.random.default_rng(20261213)
R,C=np.mgrid[-5:6,-5:6];radius=np.maximum(abs(R),abs(C))
def save(fn,rows):
 with open(fn+'.csv','w',newline='')as fd:
  wr=csv.DictWriter(fd,fieldnames=list(rows[0]),lineterminator='\n');wr.writeheader()
  for r in rows:wr.writerow({k:round(z,6)if isinstance(z,(float,np.floating))else z for k,z in r.items()})

def candidates(h):
 # geodesic to sites + signed offsets for vector controls
 a=A[h]
 I,J=np.mgrid[5:86,5:86].reshape(2,-1)
 w=a[I[:,None,None]+R,J[:,None,None]+C]
 bg=np.nanmedian(w[:,radius>2],axis=1)
 sigma=np.nanmedian(abs(w[:,radius>2]-bg[:,None]),axis=1)*1.4826
 sigma=np.maximum(sigma,1e-6)
 z=(a[I,J]-bg)/sigma
 n=np.isfinite(w).sum(axis=(1,2))
 flank=((w[:,5,4]+w[:,5,6])/2-bg)/sigma
 vert=((w[:,4,5]+w[:,6,5])/2-bg)/sigma
 zn=(np.nanmax(w[:,radius==1],axis=1)-bg)/sigma
 peak=(a[I,J]==np.max(w[:,radius<=2],axis=1))
 ok=(n>=118)&np.isfinite(w[:,radius<=2]).all(axis=1)
 interior=((I+u[h]-45)%16>=2)&((I+u[h]-45)%16<=13)
 idx=ok&peak
 k=int(kid[h]);xs=X[h,I,J];ys=Y[h,I,J]
 azi,_,dist=G.inv(np.full(len(xs),x[k]),np.full(len(xs),y[k]),xs,ys)
 points=np.column_stack((dist*np.sin(np.radians(azi)),dist*np.cos(np.radians(azi))))
 return dict(I=I,J=J,bg=bg,sigma=sigma,z=z,flank=flank,vert=vert,zn=zn,ok=ok,peak=peak,interior=interior,points=points,D=dist)
def run():
 rows=[];controls=[];saved=[]
 for h in np.where((moon>10000)&(scan==0))[0]:
  k=int(kid[h]);name=labels[k]
  r=candidates(h); ok=r['ok'];eligible=ok&(r['D']<=1500)
  mask0=eligible&r['peak'];n=sum(mask0)
  chosen=mask0 if n else eligible
  meta=dict(name=name,day=int(day[h]),mask=int(mask[h]),nearestM=delta[h],moon=moon[h]/100,zenith=zen[h]/100,peaks=n,good=sum(eligible))
  if chosen.any():
   best=np.where(chosen,r['z'],-np.inf).argmax()
   i,j=r['I'][best],r['J'][best]
   sky=mask0[best]and(r['z'][best]>=8)
   valid=sky and r['interior'][best]
   out={a:r[a][best]for a in ('D','bg','sigma','z','zn','flank','vert')}
   out.update(dict(I=int(i-45+u[h]),J=int(j-45+v[h]),raw=A[h,i,j],excess=A[h,i,j]-r['bg'][best],inside=int(r['interior'][best]),seen=int(sky),main=int(valid)))
   if valid:saved.append((h,i,j))
  else:out={a:''for a in ('D','bg','sigma','z','zn','flank','vert','I','J','raw','excess','inside','seen','main')}
  rows.append(meta|out)
  if name=='candidate':continue
  # Uniform area random shifts. Count sites with at least one passing peak within 1500 m.
  theta=rng.uniform(0,2*np.pi,512);rad=np.sqrt(rng.uniform(5e3**2,20e3**2,512))
  centers=np.column_stack([rad*np.cos(theta),rad*np.sin(theta)])
  ix=ok&r['peak']&(r['z']>=8)
  ix0=ok
  def near(sel):
   return cKDTree(r['points'][sel]).query(centers)[0]<=1500
  possible=near(ix0)
  controls.append(dict(name=name,day=int(day[h]),N=sum(possible),seen=sum(near(ix)),strict=sum(near(ix&r['interior'])),low=sum(near(ix&(r['flank']< -1.612429))),matched=sum(near(ix&(r['z']<20)&(r['bg']<.5)&(r['sigma']<.15)))))
 save('radius',rows);save('shifts',controls)
 for name in labels:
  sub=[q for q in rows if q['name']==name];a0=[q for q in sub if q['seen']==1];b0=[q for q in sub if q['main']==1]
  ctl=[q for q in controls if q['name']==name]
  print(name,len(sub),len(a0),len(b0),sum(q['seen']for q in ctl),sum(q['N']for q in ctl),
    [[int(q['day']),round(q['D']/1e3,2),round(q['bg'],2),round(q['z'],1),round(q['flank'],2)]for q in a0])
if __name__=='__main__':run()
