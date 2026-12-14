import csv,sys,os,hashlib
from concurrent.futures import ThreadPoolExecutor
from drift import *
def origin(name):
 return Path(sys.argv[1])/name
def run():
 for line in Path('inputs.sha256').read_text().splitlines():
  sha,name=line.split()
  assert hashlib.sha256(origin(name).read_bytes()).hexdigest()==sha
 base=load(origin('indian_holdout/ocean.npz'))
 points=sorted(csv.DictReader(origin('terminalfootprint/mapped.csv').open()),key=lambda r:float(r['lat']))
 assert len(points)==313
 groups=dict(A=(92.69278,-34.81045),SE=(92.435,-35.87),index12062=(92.67003,-34.83235),ref=(92.8,-35.6))
 for name,p in [('south',points[0]),('north',points[-1])]:
  groups[name]=float(p['lon']),float(p['lat'])
 print(groups)
 cases={'primary':{},'replicate':dict(seed=6371),'extra_only':dict(theta=0,turn=20),'left10':dict(theta=10),'zero':dict(theta=0),'right':dict(theta=-20),'wind':dict(extra=0),'half':dict(extra=.05),'high':dict(extra=.15),'3h':dict(h=.125),'k25':dict(k=25),'k400':dict(k=400),'lowwind':dict(low=2)}
 def simulate(item):
  name,opts=item
  args=dict(theta=20,extra=.1,frac=.012,k=100,h=.25,seed=370732)
  args.update(opts)
  n=4096;rng=np.random.default_rng(args['seed']+7)
  angle=rng.uniform(-np.pi,np.pi,n);rad=np.sqrt(rng.random(n))*1e4/111195.0802335329
  data=[]
  for site,(x,y) in groups.items():
   xy=np.column_stack([x+rad*np.cos(angle)/np.cos(np.radians(y)),y+rad*np.sin(angle)])
   z=integrate(base,xy,508,[(55.5,-21.1,508)],start=1/72,**args)
   assert np.all(z[:,4]==np.minimum(z[:,5],z[:,6]))
   data.append([name,site,n,*[int((z[:,4]<=r).sum())for r in [50,100,200]],int((z[:,5]<=100).sum()),int((z[:,6]<=100).sum()),int(sum(z[:,3]==1)),int(sum(z[:,3]==2))])
  print(name,[r[4] for r in data],flush=True)
  return data
 with ThreadPoolExecutor(4) as pool:
  with open('hits.csv','w')as out:
   w=csv.writer(out);w.writerow('case site n r50 r100 r200 early late exited dry'.split())
   for data in pool.map(simulate,cases.items()):w.writerows(data);out.flush()
if __name__=='__main__':run()
