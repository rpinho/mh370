from transfer import *
import november as west
z=np.load('../../flapwindqc/src/valid_508.npz')
coarse,wn=load(Y/'ocean.npz')
def grid(n,ncar=False):
 val=np.stack([z[k+str(n)]for k in 'uv'],axis=-1)
 units=np.rint(val*10)
 assert np.max(abs(val-units*.1))<3e-6
 if ncar:units+=np.stack([z[k+'6_ncar_minus_psl_tenths']for k in 'uv'],axis=-1)
 v=Grid(z['lon'],z['lat'],z['day'+str(n)],units.astype('f')*.1)
 return v
winds={'v12':grid(12),'v6':grid(6),'v6b':grid(6,True)}
assert np.array_equal(winds['v12'].values,wn.values[z['idx12']])
assert np.array_equal(winds['v12'].tx,wn.tx[z['idx12']]+.25)
assert np.array_equal(winds['v12'].values,winds['v6'].values[::2])
assert np.any(winds['v6b'].values!=winds['v6'].values)
os.chdir(Y)
try:w,_=stokes()
finally:os.chdir(here)
native=ocean(17,1,1,[])
sets={'coarse':coarse,'native':native}
expected={(r['grid'],int(r['seed']),r['site']):r['sha256'] for r in rows('validruns.csv') if r['wind']=='valid'}
def one(job):
 name,seed=job;first=sets[name];n=2048
 rng=np.random.default_rng(seed+7)
 angle=rng.uniform(-np.pi,np.pi,n);rad=np.sqrt(rng.random(n))*1e4/111195.0802335329
 result=[]
 for site,(x,y)in list(origins().items())[:2]:
  xy=np.column_stack([x+rad*np.cos(angle)/np.cos(np.radians(y)),y+rad*np.sin(angle)])
  for label,wind in winds.items():
   a=sim(first,coarse,wind,w,509,xy,seed=seed)
   sha=hashlib.sha256(a.tobytes()).hexdigest()
   if label=='v12':assert sha==expected[name,seed,site]
   result.append([name,seed,site,label,*(np.sum(a[:,i]<=r) for i,r in [(4,50),(4,100),(4,200),(6,100),(7,100)]),*(np.sum(a[:,3]==k)for k in (1,2)),sha])
 print(name,seed,flush=True)
 return result
with ThreadPoolExecutor(4)as ex:table=[r for block in ex.map(one,[(name,seed)for seed in range(115001,115017)for name in sets])for r in block]
save('dense','grid seed site wind r50 r100 r200 late east exit dry sha256',table)
draw=np.random.default_rng(62013).integers(16,size=(65536,16))
out=[]
for name in sets:
 v=np.array([r[4:11]for r in table if r[0]==name]).reshape(16,2,3,7)/2048
 for j,metric in enumerate('r50 r100 r200 late east exit dry'.split()):
  for k,label in enumerate(winds):
   m=v[:,:,k,j];d=m[:,1]-m[:,0];ci=np.quantile(d[draw].mean(1),[.025,.975])
   out.append([name,metric,label,*m.mean(0),d.mean(),*ci,sum(d>0)])
save('densesummary','grid metric wind A SE SEminusA lo hi npos',out)
prior={(r['grid'],r['seed'],r['site']):float(r['retained'])for r in rows('phaseall.csv')if r['shift']=='6'}
res=[]
for label,wind in winds.items():
 west.w=wn;west.wind=wind
 with ThreadPoolExecutor(4)as ex:tb=[r for block in ex.map(west.calc,[(name,g,s,.012,0)for s in range(71311,71323)for name,g in sets.items()])for r in block]
 if label=='v12':assert all(prior[r[0],str(r[1]),r[2]]==r[6]for r in tb)
 for name in sets:
  m=np.array([[r[6]for r in tb if r[0]==name and r[2]==site]for site in ['A','SE']])*100
  res.append([name,label,*m.mean(1),np.mean(m[0]-m[1]),(m[0]>m[1]).sum()])
save('densewa','grid wind A SE AminusSE npos',res)
