from pathlib import Path
import numpy as np,pyproj,csv,json,hashlib,zlib
from scipy.ndimage import label
def save(path,rows):
 with open(path,'w') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader()
  for q in rows:w.writerow({k:(f'{v:.9g}'if isinstance(v,(float,np.floating))else v)for k,v in q.items()})
def sha(b):return hashlib.sha256(b).hexdigest()
meta=json.loads(Path('meta.json').read_text())
r0,c0,nr,nc=meta['bounds']
def terrain():
 b=Path('ga.blocks').read_bytes()
 g=np.zeros((nr,nc),'<f4')
 i,j=np.mgrid[r0:r0+nr,c0:c0+nc]
 for key,(o,start,size,digest)in meta['blocks'].items():
  raw=b[o:o+size];assert sha(raw)==digest
  a=np.frombuffer(zlib.decompress(raw),'<f4').reshape(512,512)
  m=(i//512)*meta['tilecols']+j//512==int(key)
  g[m]=a[i[m]%512,j[m]%512]
 assert sha(g.tobytes())==meta['sha256subset']
 return np.where(g< -1.e6,np.nan,g).astype(float)
Z=terrain()
def ij(lon,lat):
 x=np.radians(lon)*6378137;y=np.arcsinh(np.tan(np.radians(lat)))*6378137
 return np.stack([(-1065000-y)/150-.5-r0,(x-8835300)/150-.5-c0],axis=-1)
def ll(i,j):
 x=8835300+(c0+j+.5)*150;y=-1065000-(r0+i+.5)*150
 return np.degrees(x/6378137),np.degrees(np.arctan(np.sinh(y/6378137)))
def sample(q,kind='bi',z=Z):
 i,j=np.moveaxis(q,-1,0)
 u,v=i.astype(int),j.astype(int)
 du=i-u;dv=j-v
 a,b,c,d=z[u,v],z[u+1,v],z[u,v+1],z[u+1,v+1]
 w=du*dv if kind=='bi' else (np.minimum(du,dv)if kind=='diag'else np.maximum(0,du+dv-1))
 return a+du*(b-a)+dv*(c-a)+w*(d-c-b+a)
GP=json.loads(Path('gp.json').read_text())
blob=Path('gp.blocks').read_bytes()
marks=json.loads(Path('summary.txt').read_text().split('\n',2)[2])
centers=np.array([q['centroid_deg']for q in marks])
def pixels(s):
 r,c,u,h=GP['windows'][s]
 def block(i,j):
  pos,n,d,_=GP['blocks'][f'{i},{j}'];raw=blob[pos:pos+n];assert sha(raw)==d
  return np.frombuffer(zlib.decompress(raw),GP['dtype']).reshape(512,512)
 im=np.block([[block(i,j)for j in range((c-u)//512,(c+u)//512+1)]for i in range((r-u)//512,(r+u)//512+1)])
 v,w=(r-u)%512,(c-u)%512
 im=im[v:v+2*u+1,w:w+2*u+1]
 assert sha(im.tobytes())==h
 lab,n=label(im==0)
 sizes=np.bincount(lab.ravel());sizes[0]=0
 i,j=np.where(sizes[lab]>=300)
 k=np.argmin((i-u)**2+(j-u)**2)
 i,j=np.where(lab==lab[i[k],j[k]])
 assert len(i)==marks[s]['native'] and min(i.min(),j.min(),2*u-i.max(),2*u-j.max())>0
 a,_,x,_,e,y=GP['trans']
 lon=x+a*(c-u+j+.5);lat=y+e*(r-u+i+.5)
 assert np.allclose(centers[s],[lon.mean(),lat.mean()],atol=5.1e-8,rtol=0)
 return lon,lat
def local(s):
 lo,la=centers[s]
 return pyproj.Proj(proj='aeqd',lat_0=la,lon_0=lo,ellps='WGS84')
def make(s,view):
 proj=local(s);lon,lat=pixels(s);xy=np.column_stack(proj(lon,lat))
 rows=[q for q in csv.DictReader(open('lines.csv')) if q['outer_m']=='160' and q['buffer_m']=='50'and int(q['site'])==s and int(q['view'])==view]
 rays=[]
 for q in rows:
  a,b=[np.array(proj(*[float(q[u+'_'+k])for k in ['lon','lat']]))for u in ['start','end']]
  L=np.linalg.norm(b-a);U=(b-a)/L;V=np.array([-U[1],U[0]])
  cross=(xy-a)@V;along=(xy-a)@U
  sel=(cross>=40)&(cross<=160)&(along>=0)&(along<=L)
  if not sel.any():continue
  origin=xy[sel]-cross[sel,None]*V
  start=ij(*proj(*origin.T,inverse=True));end=ij(lon[sel],lat[sel])
  rays.append(np.column_stack([np.flatnonzero(sel),start,end,cross[sel]]))
 data=np.vstack(rays);assert np.array_equal(np.unique(data[:,0]),np.arange(len(lon)))
 return data[:,0].astype(int),data[:,1:3],data[:,3:5],data[:,5]
if __name__=='__main__':
 for s,(x,y) in enumerate(centers):
  p=ij(x,y);i,j=np.rint(p).astype(int);B=Z[i-8:i+9,j-8:j+9]
  print(s,p,sample(p),B.min(),B.max(),[len(make(s,v)[0])for v in (0,1)])
