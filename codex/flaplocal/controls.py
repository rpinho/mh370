from score import *
from itertools import product
def invalid(f):
 try:f()
 except (ValueError,AssertionError,LookupError,struct.error):return
 raise ValueError('accepted invalid input')
def synthetic():
 rng=np.random.default_rng(271878)
 # constant eastward vector at fixed latitude follows a parallel (exact, not minimum-length geodesic)
 t=np.array([0.,360.]);y=np.array([-42.,-28.]);x=np.array([68.,116.]);uv=np.zeros((2,2,2,2));f=(t,y,x,uv);wind=(t,y,x,uv.copy())
 n=4096;err=0.
 for _ in range(n):
  p=rng.uniform([90,-38],[94,-32]);speed=rng.uniform(-.8,.8);air=rng.uniform(-12,12);alpha=rng.choice([0.,.012,.03])
  uv[...,0]=speed;wind[-1][...,0]=air
  a,fail=predict(f,wind,alpha,p,360)
  b=p.copy();phi=np.deg2rad(p[1])
  b[0]+=np.rad2deg((speed+alpha*air)*3600*360*np.sqrt(1-.0066943799901413165*np.sin(phi)**2)/6378137/np.cos(phi))
  assert fail<0
  err=max(err,km(a,b))
 assert err<1e-6
 uv[...,0]=0
 assert np.array_equal(predict(f,wind,0,p,360)[0],p)
 assert predict(f,wind,0,[120.,-32.],360)[1]==0
 # truncated binary, incorrect count, extra data, missing time bracket or nonmonotone axis
 b=(raw/'h2006_1089_1152').read_bytes()
 h,a=b.split(b'Data:\n')
 for blob in (b[:-4],b+b'!',h+b'Data:\n'+b'\0\0\0\2'+a[4:]):
  invalid(lambda:unpack(blob,['i4','i4']))
 for hours in ([0.,359.],[1.,360.],[0.,0.]):
  invalid(lambda:join([(np.array(hours),y,x,uv)],zero,zero+dt.timedelta(hours=360),360))
 # brute force randomization check
 for ncase in (1,3,6,9,12):
  d=rng.normal(size=ncase);truth=np.mean(np.abs(np.array(list(product([-1,1],repeat=ncase)))@d)>=abs(d.sum())-1e-7)
  assert randomize(d)==truth
 print('Constant-flow injections',n,'max discrepancy < 0.001 m. Invalid payloads and time brackets rejected. Brute force sign-flips matched.')
def permute():
 q={r['id']:r for r in csv.DictReader(open('cohort.csv'))}
 pred=list(csv.DictReader(open('predictions.csv')))
 rng=np.random.default_rng(567817)
 out=[]
 for tag in ('23','20'):
  ids=[r['id'] for r in pred if r['model']==tag and float(r['wind'])==.012]
  n=len(ids)
  def xy(keys,rows):
   return np.array([[float(r[k])for k in keys] for r in rows])
  initial=xy(('x','y'),[q[i] for i in ids])
  actual=xy(('lon','lat'),[q[i] for i in ids])
  az,_,dist=G.inv(*initial.T,*actual.T)
  s=np.stack([rng.permutation(n)for _ in range(8192)])
  x,y=np.broadcast_to(initial.T[:,None,:],(2,len(s),n))
  obs=np.stack(G.fwd(x,y,az[s],dist[s])[:2],axis=-1)
  errs=[]
  for model in ('H',tag):
   pos=xy(('lon','lat'),[next(r for r in pred if r['id']==i and r['model']==model and float(r['wind'])==.012) for i in ids])
   orig=G.inv(*pos.T,*actual.T)[2]/1000
   shuffled=G.inv(*np.broadcast_to(pos,obs.shape).transpose(2,0,1),*obs.transpose(2,0,1))[2]/1000
   errs.append(shuffled)
   out.append(dict(BRAN=tag,model=model,n=n,permutations=len(s),observed=np.median(orig),shuffled_median=np.median(np.median(shuffled,axis=1)),le_actual=int((np.median(shuffled,axis=1)<=np.median(orig)).sum())))
  print('Median shuffled BRAN wins',tag,np.median((errs[0]>errs[1]).sum(1)),'of',n)
 save('shuffle',out)
if __name__=='__main__':synthetic();permute()
