from westtracks import *
import itertools
maskfile=Path('../../flapdaily/src/nominal.npz')
mm=np.load(maskfile);dates=mm['secondary_label']
assert dates.tolist()==list(map(str,np.arange(np.datetime64('2014-03-28'),np.datetime64('2014-04-03'))))
m=mm['mask'];official=mm['official_interval_only']
def index(x,y):
 j=np.floor((x-85)*20).astype(int);i=np.floor((-32-y)*20).astype(int)
 outside=(j<0)|(j>=300)|(i<0)|(i>=180)
 return np.clip(i,0,179),np.clip(j,0,299),outside
x,y=np.meshgrid(mm['lon'],mm['lat']);i,j,g=index(x,y)
assert not g.any()and np.array_equal(m[:,:,i,j],m)
rng=np.random.default_rng(703)
for val in [True,False]:
 a,b=np.where(official==val);idx=rng.integers(len(a),size=8192)
 u,v=x[a[idx],b[idx]],y[a[idx],b[idx]]
 yy,xx,out=index(u+rng.uniform(-.024,.024,8192),v+rng.uniform(-.024,.024,8192))
 assert not out.any()and (official[yy,xx]==val).all()
coarse,wind=load(Y/'ocean.npz')
os.chdir(Y)
try:w,_=stokes()
finally:os.chdir(here)
fine=ocean(2,1,1,[])
perms=list(itertools.permutations(range(6)))
def run(item):
 tag,field,case=item;wc,frac,seed=settings[case];rng=np.random.default_rng(seed+1)
 angle=rng.uniform(-180,180,n);radius=np.sqrt(rng.uniform(size=n))*10000
 path=tag+'-'+case;air=np.load(folder/(path+'.npz'))['air']
 rows=[];checks=[]
 for i,(name,(x,y))in enumerate(locations.items()):
  src=np.stack(G.fwd(np.full(n,x),np.full(n,y),angle,radius)[:2],axis=1)
  out=np.zeros((n,4));out[:,:2]=src
  steps=108;values=np.full((steps+1,n,2),np.nan,np.float32)
  native.track(values.ctypes.data_as(FP),field,wind,w,wc,0,n,out.ctypes.data_as(DP),seed,1/72,steps,.25,100,frac,0,0,0,0,1,0,None)
  assert np.array_equal(values[36:53],air[:,i*n:(i+1)*n]) and np.isfinite(values).all()
  for offset in [-1,0,1]:
   start=(20+offset)*4
   u,v=values[start:start+24].astype(float).reshape(6,4,n,2).transpose(3,0,1,2)
   a,b,miss=index(u,v)
   targets=(m[:,:,a,b]&~miss).any(3)
   known=(official[a,b]&~miss).any((0,1))
   counts=[]
   for k,r in enumerate(mm['radius_km']):
    z=targets[np.arange(6),k,np.arange(6)]
    counts.append(z.any(0).sum())
    rows.append([path,name,offset,r,n,miss.any((0,1)).sum(),known.sum(),counts[-1],*z.sum(1)])
   assert counts==sorted(counts)
   if offset==0:
    hits=np.array([targets[list(p),2,np.arange(6)].any(0).sum()for p in perms])
    assert hits[0]==counts[2]
    checks.append([path,name,counts[2],hits.min(),np.median(hits),hits.max(),(hits>=hits[0]).sum(),known.sum()])
 return rows,checks
jobs=[(tag,f,c)for tag,f in [('coarse',coarse),('fine',fine)]for c in settings]
with ThreadPoolExecutor(4)as pool:data=list(pool.map(run,jobs))
save('datetest','case site offset radius n outside interval nominal mar28 mar29 mar30 mar31 apr1 apr2',[z for a,b in data for z in a])
save('dateperm','case site nominal low median high ge_of_720 interval',[z for a,b in data for z in b])
print(hashlib.sha256(maskfile.read_bytes()).hexdigest())
