from optimize import *
from verify import verify_one,newchecks
def checks():
 gates()
 rng=np.random.default_rng(415)
 f=rng.random(4096);l=rng.uniform(0,1.2,len(f))
 a=.034+.051*l*l;b=.024+.047*l*l
 obs=a+f*(b-a)
 y=(.034+.051*l*l-obs)/(.01+.004*l*l)
 err=abs(y-f)
 removed=sum(abs(y-rng.permutation(f))<1e-9)
 print('polar inversion',max(err),removed)
 assert max(err)<1e-12 and removed<5
def pack(z):
 x=np.zeros(7);x[[3,6]]=z[:2]
 return x
def res(z):
 return trial(pack(z),501,step=.24,mix=z[2])
def fit():
 checks()
 z=json.load(open('fit_r1.json'))[0]
 start=np.array(z['x'])[[3,6]]
 all=[]
 for f in [0.,.25,.5,.75,1.,None]:
  if f!=None:
   a=root(lambda w:res([*w,f])[[0,2]],start,tol=1e-8)
   x=np.r_[a.x,f]
  else:
   a=root(lambda w:res(w)[:3],np.r_[start,.5],tol=1e-8)
   x=a.x
  y=res(x)
  print('fit',f,a.success,x,'res',y[:3],'gates',np.round(constraints(y),4),flush=True)
  assert np.max(abs(y[[0,2]]))<.05
  all.append(dict(case=str(f)if f!=None else 'solve',status=str(a.message),end=501,x=pack(x).tolist(),mix=float(x[2]),res=y.tolist()))
 json.dump(all,open('fits.json','w'),indent=2)
 return all
if __name__=='__main__':
 rows=fit()
 newchecks(rows)
 args=[(r,p,e)for r in rows for p in ['R1','R2']for e in ['air','ground']]
 with ProcessPoolExecutor(4)as pool:
  results=list(pool.map(verify_one,args))
 write('polar.csv',results)
