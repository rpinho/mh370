from pathlib import Path
import numpy as np, csv
from pyproj import Geod
from scipy.spatial import cKDTree
from datetime import datetime,timezone
g=Geod(ellps='WGS84')
def read():
 chunks=[]
 for k,path in enumerate(sorted(Path('records').glob('*.csv.gz'))):
  a=np.loadtxt(path,delimiter=',',skiprows=1)
  a[:,0]+=k*100000
  chunks.append(a)
 u=np.concatenate(chunks)
 return u[np.lexsort((u[:,1],u[:,0]))]
def dist(x,y,xx,yy):return g.inv(*np.broadcast_arrays(x,y,xx,yy))[2]/1000
def point(x,y,az,km):return g.fwd(*np.broadcast_arrays(x,y,az,km*1000))[:2]
def angle(a,b):return np.abs((a-b+180)%360-180)
def streak(heading,allowed):
 turns=angle(heading[:-1],heading[1:])
 m=np.r_[False,allowed[:-2]&allowed[1:-1]&allowed[2:]&(turns[:-1]<=15)&(turns[1:]<=15)&(angle(heading[:-2],heading[2:])<=15),False]
 return m|np.r_[m[1:],False]|np.r_[False,m[:-1]]
def classify(a,hours=4,net=False):
 ids,t,row,x,y,c,s=a.T
 if np.any((np.diff(ids)==0)&(np.diff(t)<=0)):raise ValueError('duplicate epochs need review')
 az,baz,d=g.inv(x[:-1],y[:-1],x[1:],y[1:])
 hours_diff=np.diff(t)/3600
 speed=d/1852/np.where(hours_diff>0,hours_diff,1)
 ok=(hours_diff<hours)&(hours_diff>0)&(np.diff(ids)==0)
 move=ok&(c[:-1]<360)&(c[1:]<360)&(angle(az,c[:-1])<=20)&(angle(baz+180,c[1:])<=20)
 def rows(lo,hi,cutlow,cuthigh):
  q=(s>=cutlow)&(s<=cuthigh)
  allowed=move&q[:-1]&q[1:]&(speed>=lo)&(speed<=hi)
  if not net:return streak(az,allowed)
  basis=g.inv(x[:-3],y[:-3],x[3:],y[3:])[0]
  good=np.logical_and.reduce([allowed[j:j+len(basis)]&(angle(az[j:j+len(basis)],basis)<=15)for j in range(3)])
  return np.logical_or.reduce([np.pad(good,(j,2-j))for j in range(3)])
 slow=rows(1.5,9,1,10);fast=rows(10,25,9,26)
 mid=(t[1:]+t[:-1])/2
 u,v=point(x[:-1],y[:-1],az,d/2000)
 j=np.flatnonzero(slow);rec=np.zeros(len(d),bool)
 # Exact geodesic test after conservative spatial pruning
 if len(j):
  z=np.stack([ids[j]*1000,u[j]*82,v[j]*106],1)
  p,q=j[cKDTree(z).query_pairs(61,output_type='ndarray')].T
  delta=abs(mid[p]-mid[q])/3600
  sel=(delta>=5)&(delta<=21*24)&(angle(az[p],az[q])>=155)&(dist(u[p],v[p],u[q],v[q])<=60)
  rec[p[sel]]=rec[q[sel]]=True
 labels=np.full(len(d),'other',dtype='U10')
 labels[~ok]='gap';labels[fast]='transit';labels[slow]='line';labels[rec]='return'
 return labels,az,d/1000,u,v,hours_diff,speed
def view(image,x,y):
 flags=[]
 for k in range(4):
  L,T,dx,dy,w,h=image['ref'+str(k)]
  j=np.floor((x-L)/dx).astype(int);i=np.floor((T-y)/dy).astype(int)
  m=(i>=0)&(j>=0)&(i<h)&(j<w)
  ok=np.zeros(len(i),bool)
  ok[m]=((image['mask'+str(k)][i[m],j[m]//8]>>(7-j[m]%8))&1)>0
  flags.append(ok)
 return np.stack(flags,1)
def sites():
 return [(q['name'],float(q['lon']),float(q['lat']))for q in csv.DictReader(open('targets.csv'))]
def save(name,rows):
 with open(name+'.csv','w')as f:
  w=csv.DictWriter(f,list(rows[0]),lineterminator='\n');w.writeheader()
  for q in rows:w.writerow({k:round(v,6) if type(v)in [float,np.float64]else v for k,v in q.items()})
def utc(t):return datetime.fromtimestamp(t,tz=timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
def tests():
 rng=np.random.default_rng(7701);n=4096
 x=rng.uniform(88,93,n);y=rng.uniform(-38,-34,n);az=rng.uniform(0,360,n)
 K=rng.uniform(3,6,n)
 d=np.arange(4)
 # Synthetic reciprocal lines offset by 3 km, with a gap
 u,v=point(x[:,None],y[:,None],az[:,None],K[:,None]*1.852*d)
 dx,dy=point(u[:,::-1],v[:,::-1],az[:,None]+90,np.full_like(u,3.))
 sx=np.concatenate([u,dx],1);sy=np.concatenate([v,dy],1)
 z=np.zeros((n,8,7));z[:,:,0]=np.arange(n)[:,None]
 z[:,:,1]=3600*np.array([0,1,2,3,13,14,15,16])
 z[:,:,3]=sx;z[:,:,4]=sy;z[:,:,5]=(az[:,None]+np.array([0]*4+[180]*4))%360;z[:,:,6]=K[:,None]
 j=classify(z.reshape(-1,7))[0]
 assert sum(j=='return')==6*n
 assert sum(classify(z.reshape(-1,7),net=True)[0]=='return')==6*n
 z[:,:,5]=(z[:,:,5]+90)%360
 assert not np.any(classify(z.reshape(-1,7))[0]=='return')
 assert not np.any(classify(z.reshape(-1,7),net=True)[0]=='return')
 z[:,:,5]=(z[:,:,5]-90)%360;z[:,:,1]*=6
 assert not np.any(classify(z.reshape(-1,7))[0]=='return')
 target=rng.uniform(20,240,n)
 a,b=point(x,y,az,target)
 assert np.max(abs(dist(x,y,a,b)-target))<1e-7
 assert sum(abs(dist(x,y,a,b)-target[rng.permutation(n)])<.001)<6
 print('4096 reciprocal lines, time and course controls and shuffled positions')
if __name__=='__main__':tests()
