from official import *
from concurrent.futures import ThreadPoolExecutor
import time
P=Path('../arc'+Path.cwd().name);P.mkdir(exist_ok=True)
grid=np.loadtxt('geometry.csv',skiprows=1,delimiter=',')
assert np.max(abs(grid[:,1]-c.ARC_LONS))<1e-9
cases2=['proxy','sea','high','alternate','west','east']
def job(q):
 seed,k,j=q
 a,d=prepare(64101+seed,k,j,500)
 out=[]
 for idx in range(6):
  b=a.copy()
  if idx:b[:,1]+=grid[j,idx+1]-c.ARC_LONS[j]
  out.append([run(variants['dry'],model,b,d)[:,4:]for model in [0,1]])
 return np.array(out,dtype='i2')
def runall():
 start=time.time()
 with ThreadPoolExecutor(7)as ex:
  for seed in range(16):
   fresh=np.array(list(ex.map(job,[(seed,k,j)for k in range(3)for j in range(31)])))
   a=fresh.reshape(3,31,6,2,500,4).transpose(3,2,0,1,4,5)
   assert np.array_equal(a[:,0],np.load(f'../eventssrc/seed{seed}.npy')[:,2])
   p=P/f'seed{seed}.npy';np.save(p,a);print(seed,hashlib.sha256(p.read_bytes()).hexdigest(),round(time.time()-start,1))
def assess():
 rows=[];hashes=[];arr=[]
 for j in range(16):
  p=P/f'seed{j}.npy';arr.append(np.load(p));hashes.append([p.name,hashlib.sha256(p.read_bytes()).hexdigest()])
 save('arcevents','file sha256',hashes)
 a=np.array(arr);base={}
 for t,model in enumerate(cases):
  for j,case in enumerate(cases2):
   for b,panel in [('all',a),('first',a[:8]),('second',a[8:])]:
    k=make(panel[:,t:t+1,j])
    for name in ['original','ten_mix','three_mix','early_mix','no4_mix']:
     obs=catalog[name];p=i.compute_posterior(k,obs).posterior
     key=(model,b,name)
     if j==0:base[key]=p
     d=base[key]
     rows.append([model,case,b,name,*summary(p),p@c.ARC_LATS-d@c.ARC_LATS,abs(p-d).sum()/2])
 save('arcresult','model launch block panel mean mode log10_345_vs_38 mass345_36 shift tv',rows)
if __name__=='__main__':
 runall();assess()
