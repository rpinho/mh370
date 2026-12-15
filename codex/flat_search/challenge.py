"""Second platform challenge at preselected coordinates. No image alignment fitting."""
from screen import *
from scipy.optimize import linear_sum_assignment
from scipy.spatial.distance import cdist
def read(file):
 with open(file+'.csv') as f:return list(csv.DictReader(f))
def match(p,q,r):
 if not len(p) or not len(q):return 0,0.
 D=cdist(p,q)
 i,j=linear_sum_assignment(np.where(D<=r,D,r*(len(p)+len(q)+1)))
 v=D[i,j];v=v[v<=r]
 return len(v),float(v.sum())
def orient(p,q):
 n0,d0=match(p,q,15)
 if n0==0:return n0,d0,3600
 # Approximate positional invariance while preserving the radial distribution and internal pattern.
 seen=1
 for k in range(1,3600):
  a=np.deg2rad(k/10);c,s=np.cos(a),np.sin(a)
  u=q@np.array([[c,s],[-s,c]])
  n,d=match(p,u,15)
  seen+=int(n>n0 or (n==n0 and d<=d0+1e-8))
 return n0,d0,seen
def set0(block,i,j,threshold):
 lon,lat=xy(raster(1),block)
 z,X,Y=getblock(block,lon,lat)
 a,q,g=seam(z,X,Y,X[j],Y[i])
 r,good,s=signal(z,X,Y);p=patches(r,good,X,Y,threshold)
 p=p-[X[j],Y[i]];p=p[np.linalg.norm(p,axis=1)<=100]
 free=outside(p,a,q)
 return z,X-X[j],Y-Y[i],p,free,a,q
def set1(lon,lat):
 z,X,Y=strip(0,lon,lat,160);dist=np.hypot(X,Y[:,None])
 cover=float((z[dist<=100]>0).mean());decoded=bool((z[dist<=300]>=0).all())
 if not decoded or cover<.95:return z,X,Y,cover,decoded,None
 r,good,s=signal(z,X,Y)
 p=patches(r,good,X,Y,4);p=p[np.linalg.norm(p,axis=1)<=100]
 return z,X,Y,cover,decoded,p
def compare(row,N,t):
 b,i,j=map(int,(row['block'],row['row'],row['col']));lon,lat=map(float,(row['lon'],row['lat']))
 z,X,Y,c,free,a,q=set0(b,i,j,t)
 p=c[free]
 assert len(p)==int(row[f'free{t}']) and a==int(row['az']) and q==int(row['offset'])
 au,x,y,cover,decoded,r=set1(lon,lat)
 nm=nearest((lon,lat),Case())[0]
 entry=dict(**row,nm=round(nm,3),auv_cover=round(cover,4),decoded=int(decoded),auv_dark='',match15='',match30='',all15='',distance_sum='',as_good='',tail='',adjusted='',escalate=0)
 if r is not None:
  n,d,k=orient(p,r)
  entry.update(auv_dark=len(r),match15=n,match30=match(p,r,30)[0],all15=match(c,r,15)[0],distance_sum=round(d,3),as_good=k,tail=round(k/3600,6),adjusted=round(min(N*k/3600,1),6),escalate=int(n>=3 and N*k<=180 and t==5))
 return entry
def run(t):
 rows=read('passed'+str(t));N=len(rows)
 out=[]
 for j,row in enumerate(rows):
  out.append(compare(row,N,t))
  if j%20==0:print(j,N,t,flush=True)
 if not out:return
 save('challenge'+str(t),out)
if __name__=='__main__':run(5);run(4)
