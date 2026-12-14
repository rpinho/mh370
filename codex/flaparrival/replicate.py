from transfer import *
from scipy.stats import t as student
def run():
 coarse,wind=load(Y/'ocean.npz')
 os.chdir(Y)
 try:w,_=stokes()
 finally:os.chdir(here)
 manifest=[];first=ocean(2,1,1,manifest)
 n=2048
 def compute(seed):
  rng=np.random.default_rng(seed+7)
  angle=rng.uniform(-np.pi,np.pi,n);rad=np.sqrt(rng.random(n))*1e4/111195.0802335329
  for label,(x,y)in list(origins().items())[:2]:
   xy=np.column_stack([x+rad*np.cos(angle)/np.cos(np.radians(y)),y+rad*np.sin(angle)])
   z=[]
   for shift,limit in [(0,0),(0,30),(1,0),(1000,0)]:
    p=xy.copy()
    if shift:
     p=np.stack(G.fwd(*xy.T,np.full(n,90.),np.full(n,float(shift)))[:2],axis=1)
     assert np.max(abs(G.inv(*xy.T,*p.T)[2]-shift))<1e-6
    z.append(sim(first,coarse,wind,w,limit,p,seed=seed))
   np.save(f'../raw/r{seed}-{label}.npy',z)
  print('done',seed,flush=True)
 with ThreadPoolExecutor(5)as pool:list(pool.map(compute,seeds))
def evaluate():
 inp=[];table=[]
 for seed in seeds:
  parts=[]
  for label in ('A','SE'):
   p=Path(f'../raw/r{seed}-{label}.npy')
   inp.append([str(p),hashlib.sha256(p.read_bytes()).hexdigest()])
   parts.append(np.load(p))
  table.append(parts)
 save('seeds','file sha256',inp)
 a=np.array(table)
 assert a.shape==(16,2,4,2048,11)
 rg=np.random.default_rng(1351);draws=rg.integers(16,size=(16384,16))
 out=[]
 for label,j,r in [('hit',4,100),('inside',4,99.4),('outside',4,100.6),('east',7,100),('cross',10,0)]:
  z=a[...,j]<=r if j!=10 else a[...,j]>=0
  d=z[:,1].mean(-1)-z[:,0].mean(-1)
  for k,name in enumerate(('base','switch30','1m','1km')):
   p=z[:,:,k];b=z[:,:,0]
   delta=d[:,k]-d[:,0]
   row=[label,name,*p.mean((0,2)),d[:,k].mean(),*np.quantile(d[draws,k].mean(1),[.025,.975]),(d[:,k]>0).sum(),delta.mean(),*np.quantile(delta[draws].mean(1),[.025,.975]),(p&b).sum()/b.sum(),(p&np.roll(b,1,0)).sum()/b.sum()]
   out.append(row)
   if label=='hit':print(label,name,np.round(row[2:],6),flush=True)
 save('repeat','endpoint case A SE diff lo hi n_positive change change_lo change_hi retained different_seed',out)
G=Geod(ellps='WGS84')
seeds=list(range(115001,115017))
if __name__=='__main__':
 if 'evaluate' not in sys.argv:run()
 evaluate()
