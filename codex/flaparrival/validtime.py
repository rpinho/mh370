from transfer import *
coarse,wind=load(Y/'ocean.npz')
os.chdir(Y)
try:w,_=stokes()
finally:os.chdir(here)
manifest=[]
native=ocean(17,1,1,manifest)
assert [list(map(str,r)) for r in manifest]==list(csv.reader(open('manifest17-1-1.csv')))[1:]
corr=Grid(wind.x0+np.arange(wind.nx)*wind.dx,wind.y0+np.arange(wind.ny)*wind.dy,wind.tx+.25,wind.values)
assert (np.diff(wind.tx)==.5).all() and np.all(corr.tx-wind.tx==.25)
sets={'coarse':coarse,'native':native}
seeds=[370732]+list(range(115001,115017))
def one(job):
 name,seed=job
 first=sets[name]
 n=4096 if seed==370732 else 2048
 rng=np.random.default_rng(seed+7)
 angle=rng.uniform(-np.pi,np.pi,n);rad=np.sqrt(rng.random(n))*1e4/111195.0802335329
 results=[];data=[]
 for j,(site,(x,y)) in enumerate(list(origins().items())[:2]):
  xy=np.column_stack([x+rad*np.cos(angle)/np.cos(np.radians(y)),y+rad*np.sin(angle)])
  def calc(g,extra=.1):return sim(first,coarse,g,w,509,xy,seed=seed,extra=extra)
  a=calc(wind);b=calc(corr);c=calc(corr,0)
  if seed==370732:
   tag='13-1-1-coarse' if name=='coarse' else '17-1-1-base'
   assert np.array_equal(a,np.load('../raw/'+tag+'.npy')[j])
   assert np.array_equal(c,calc(wind,0))
  elif name=='coarse':assert np.array_equal(a,np.load(f'../raw/r{seed}-{site}.npy')[0])
  data.append([a,b,c])
  for t,v in zip(['reference','valid','waves'],data[-1]):
   results.append([name,seed,site,t,n,*(np.sum(v[:,i]<=r)for i,r in [(4,50),(4,100),(4,200),(6,100),(7,100)]),*(np.sum(v[:,3]==k)for k in (1,2)),np.sum((v[:,4]<=100)&(a[:,4]<=100)),hashlib.sha256(v.tobytes()).hexdigest()])
 print(name,seed,[r[6]for r in results],flush=True)
 return results
with ThreadPoolExecutor(5)as pool:table=[r for rows1 in pool.map(one,[(name,s)for s in seeds for name in sets])for r in rows1]
save('validruns','grid seed site wind n r50 r100 r200 late east exit dry retained sha256',table)
draw=np.random.default_rng(62013).integers(16,size=(65536,16))
out=[]
for name in sets:
 v=np.array([r[5:13] for r in table if r[0]==name and r[1]!=370732]).reshape(16,2,3,8)/2048
 for j,endpoint in enumerate('r50 r100 r200 late east exit dry retained'.split()):
  for k,t in enumerate(['reference','valid','waves']):
   m=v[:,:,k,j];d=m[:,1]-m[:,0];change=d-(v[:,1,0,j]-v[:,0,0,j])
   ci=lambda z:np.quantile(z[draw].mean(1),[.025,.975])
   out.append([name,endpoint,t,*m.mean(0),d.mean(),*ci(d),sum(d>0),change.mean(),*ci(change)])
save('validsummary','grid endpoint case A SE SEminusA lo hi npos change changelo changehi',out)
