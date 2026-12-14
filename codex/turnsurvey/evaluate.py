import numpy as np,csv
from pyproj import Geod,Transformer
g=Geod(ellps='WGS84');inv=Transformer.from_crs(3857,4326,always_xy=True)
a=np.load('mbes.npz');X,Y,mask,z=[a[k]for k in ('X','Y','mask','z')]
def legal(v):return np.isfinite(v)&(v!=mask)
rng=np.random.default_rng(983555)
v=rng.uniform(-60,-1,(4096,7,7)).astype('f4')
v[:,3,3]=mask;v[:,2,2]=0
assert not legal(v[:,3,3]).any() and legal(v[:,2,2]).all()
assert (legal(v).sum((1,2))==48).all() and legal(np.roll(v,1,axis=1)[:,3,3]).all()
print('4096 synthetic sentinel and numeric zero controls')
r=list(csv.DictReader(open('survey.csv')))
ll=np.array([[float(a['lon']),float(a['lat'])]for a in r])
x=6378137*np.deg2rad(ll[:,0]);y=6378137*np.arcsinh(np.tan(np.deg2rad(ll[:,1])))
assert abs(X-x).max()<15 and abs(Y-y).max()<15
rows=[]
for j,row in enumerate(r):
 xm,ym=np.meshgrid(X[j]+np.arange(-140,141)*30,Y[j]-np.arange(-140,141)*30)
 U,V=inv.transform(xm.ravel(),ym.ravel())
 dist=g.inv(np.full(len(U),ll[j,0]),np.full(len(U),ll[j,1]),U,V)[2].reshape(xm.shape)
 assert min(dist[0].min(),dist[-1].min(),dist[:,0].min(),dist[:,-1].min())>3000
 assert np.argmin(dist)==dist.size//2
 ok=legal(z[j]);assert np.array_equal(ok,z[j]>-1e10)
 q=dict(row=row['row'],sample=row['sample'],center=int(ok[140,140]),intensity=round(float(z[j,140,140]),3)if ok[140,140]else '',near9=int(ok[139:142,139:142].sum()),outline=int(float(row['back'])<0))
 gap=dist[ok].min() if np.any(ok)else np.inf
 q['nearest_m']=round(float(gap),2) if gap<=3000 else ''
 for rad in [100,1000,3000]:
  q['n'+str(rad)]=int(np.sum((dist<=rad)&ok))
  q['all'+str(rad)]=int(np.sum(dist<=rad))
 rows.append(q)
with open('mbes.csv','w')as f:
 w=csv.DictWriter(f,list(rows[0]));w.writeheader();w.writerows(rows)
for key in ['1','0','control']:
 print('sample',key,'center, any 100/1000/3000, outline disagreements',*[sum(bool(r[k])for r in rows if r['sample']==key) for k in ['center','n100','n1000','n3000']],sum(r['outline']!=r['center']for r in rows if r['sample']==key))
for r in rows:
 if not r['center'] or r['row']in ['207','386','417']:print(r)
