from verify import *
from collections import defaultdict
v=defaultdict(dict)
for r in csv.DictReader(open('years.csv')):
 if not r['sha256']:continue
 b=Path(r['file']).read_bytes()
 assert hashlib.sha256(b).hexdigest()==r['sha256']
 x,c=unpack(b)
 v[int(r['year'])][int(r['doy'])]=x
def avg(x):
 q=np.isfinite(x)*c
 return np.divide(np.nansum(x*c,axis=(-1,-2)),q.sum((-1,-2)),out=np.full(x.shape[:-2],np.nan),where=q.sum((-1,-2))>0)
def stats(x):
 m=avg(x)
 pair=np.isfinite(x[1:3]).all(0);p=avg(np.where(pair,x,np.nan))
 shared=np.isfinite(x).all(0);z=avg(np.where(shared,x,np.nan))
 return [*m,m[2]-m[1],m[2]/np.mean(m[[0,1,3,4]])-1,pair.sum(),p[2]-p[1],shared.sum(),z[2]-z[1],float(m[2]==max(m))if np.isfinite(m).all()else np.nan]
rng=np.random.default_rng(731)
a=rng.uniform(20,80,(5,48,120))
assert abs(avg(a)[2]-np.average(a[2],weights=np.tile(c,(1,120))))<1e-10
for j in range(32):
 z=rng.uniform(0,100,(128,5,1,1))+np.zeros((128,5,4,8))
 z[:,2]+=200;w=np.cos(np.radians(np.linspace(-37,-39,4)))
 z[rng.random(z.shape)<.25]=np.nan
 x1=np.nanmean(z,axis=(-2,-1));x2=np.nansum(z*w[:,None],axis=(-2,-1))/(np.isfinite(z)*w[:,None]).sum((-2,-1))
 assert np.all(np.argmax(x2,axis=1)==2) and abs(x1-x2).max()<1e-9
 assert np.all(np.argmax(x2[:,[0,2,3,4,1]],axis=1)!=2)
assert len(v)==22
o=[]
for y in v:
 assert len(v[y])==5,(y,v[y].keys())
 a=np.stack([v[y][j]for j in [65,73,81,89,97]])
 o.append([y,*stats(a)])
cols='year d65 d73 d81 d89 d97 difference relative pair_count pair_delta all_count all_delta highest'.split()
with open('scores.csv','w')as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(cols);w.writerows(np.round(o,6))
a=np.array(o);assert len(set(a[:,0]))==22
for i in [3,6,7,9,11,12]:
 ok=np.isfinite(a[:,i])
 print(cols[i],a[11,i],'rank',1+(a[:,i]>a[11,i]).sum(),'of',ok.sum(),'peak',a[ok][np.argmax(a[ok,i]),:4])
print('five-bin maxima',np.nansum(a[:,-1]))
assert a[11,0]==2014 and a[11,8]==1842 and a[11,10]==190
assert a[np.isnan(a[:,5]),0].tolist()==[2022]
for k in (3,6,9):
 assert np.nanargmax(a[:,k])==11
assert np.nansum(a[:,-1])==4
with open('sensitivity.csv','w')as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['day','estimator','gate','rank','n','reference','coverage'])
 for day in [65,73,81,89,97]:
  x=np.stack([v[y][day]for y in sorted(v)])
  cover=np.isfinite(x).mean((1,2))
  for name,measure in [('weighted',avg(x)),('unweighted',np.array([np.nanmean(row) if np.isfinite(row).any() else np.nan for row in x])),('median',np.array([np.nanmedian(row) if np.isfinite(row).any() else np.nan for row in x]))]:
   for gate in [0,.25,.5,.75,.9]:
    ok=(cover>=gate)&np.isfinite(measure)
    rank=1+sum(measure[ok]>measure[11])if ok[11]else None
    w.writerow([day,name,gate,rank,sum(ok),measure[11],cover[11]])
null=rng.normal(size=(8192,5))
z=(np.argmax(null,axis=1)==2).mean()
assert .18<z<.22
print('null center maximum fraction',z)
