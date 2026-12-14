from drift import *
from pack import parse,urls
import csv,hashlib,sys,time,os
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from pyproj import Geod
R=Path('../../flapnative');Y=R/'src'
def rows(p):return list(csv.DictReader(open(p)))
def save(name,head,table):
 with open(name+'.csv','w')as fd:
  w=csv.writer(fd,lineterminator='\n');w.writerow(head.split());w.writerows(table)
def source(name):return (R/'validated' if name[-6:]<'201507'else Path('../validated'))/name
def ocean(months,dx,dt,manifest):
 old=np.load(Y/'ocean.npz')
 names=list(urls())[:2*months]
 fields=[];times=[];wet=None
 for ix,(name,url)in enumerate(names):
  p=source(name);b=p.read_bytes()
  t,a,y,x=parse(name,b)
  i=np.searchsorted(old['t'],t[::3])
  assert np.array_equal(t[::3],old['t'][i]) and np.array_equal(old[name[0]][i],a[::3,::4,::4])
  if wet is None:wet=a[0]!=-32768
  assert np.array_equal(np.broadcast_to(wet,a.shape),a!=-32768)
  manifest.append([str(p),url,len(b),hashlib.sha256(b).hexdigest(),len(i)*131*231])
  if ix%2==0:
   times.extend(t[::dt]);prev=a[::dt,::dx,::dx].copy()
  else:
   assert np.array_equal(times[-len(t[::dt]):],t[::dt])
   fields.append(np.stack([prev,a[::dt,::dx,::dx]],axis=-1))
 data=np.concatenate(fields).astype('f');data[data==-32768]=np.nan;data*=.0003051851
 return Grid(np.arange(921)[::dx]*.1+30,np.arange(521)[::dx]*.1-48,np.array(times),data)
with tempfile.TemporaryDirectory(dir='.')as tmp:
 dest=Path(tmp).resolve()/'switch.so'
 subprocess.run(['cc','-O3','-ffp-contract=off','-shared','-fPIC','switch.c','-lm','-o',dest],check=True)
 solver=c.CDLL(str(dest));solver.switchflow.argtypes=[GP,GP,F,GP,GP,F,F,I,DP,c.c_uint64,F,I,F,F,F,F,F,F,F,I,I,DP];solver.switchflow.restype=None
def origins():
 ps=sorted(rows('mapped.csv'),key=lambda r:float(r['lat']))
 assert len(ps)==313
 sites=dict(A=(92.69278,-34.81045),SE=(92.435,-35.87),index12062=(92.67003,-34.83235),ref=(92.8,-35.6))
 for k,r in [('south',ps[0]),('north',ps[-1])]:sites[k]=float(r['lon']),float(r['lat'])
 return sites
def sim(fst,base,wind,wave,limit,x,seed=370732,h=.25,theta=20.,low=0.,extra=.1,k=100.,days=508,t=1/72):
 reg=np.array([[55.5,-21.1,508.],[60,-21.1,508.]])
 out=np.full((len(x),11),np.inf);out[:,:2]=x;out[:,2:4]=0.;out[:,-1]=-1
 assert min(g.tx[-1] for g in (base,wind,wave))>=t+days
 assert fst.tx[-1]>=min(days,limit)+t and max(g.tx[0]for g in (base,wind,wave,fst))<=t
 assert h*int(days/h)==days
 solver.switchflow(fst,base,limit,wind,wave,1,0,len(x),out.ctypes.data_as(DP),seed,t,int(days/h),h,k,0,theta,extra,theta,low,1,2,reg.ctypes.data_as(DP))
 assert (out[:,4]==np.minimum(out[:,5],out[:,6])).all()
 assert np.isfinite(out[:,:4]).all() and np.isin(out[:,3],[0,1,2]).all()
 return out
def test():
 n=4096;rng=np.random.default_rng(320)
 x=rng.uniform([48,-26],[63,-25.01],(n,2))
 def fake(u,v):
  return Grid(np.array([35.,80.]),np.array([-45.,-10.]),np.array([-1.,510.]),np.broadcast_to([u,v],(2,2,2,2)).copy())
 g=fake(0,1.5);q=fake(0,0)
 for dt in [.125,.25]:
  z=sim(g,q,q,q,1.,x,days=2,h=dt,k=0,extra=0)
  assert np.allclose(z[:,1],x[:,1]+1.5*86400/111195.0802335329)
  ok=abs(x[:,0]-55.5)*111195.0802335329*np.cos(np.radians(25))<500000
  assert np.all((z[:,-1]>=0)==ok)
  assert np.max(abs(z[ok,-1]-(-25-x[ok,1])*111195.0802335329/(1.5*86400)))<1e-11
  assert np.all(sim(q,g,q,q,3,x,days=2,h=dt,k=0,extra=0)[:,-1]==-1)
 g.values[:,0,0]=np.nan
 assert (sim(g,q,q,q,2,np.array([[38,-40],[5,-39]],float),days=1)[:,3]==[2,1]).all()
 print('8192 forced and 8192 null crossing checks, dry and boundary controls passed',flush=True)
def run(nmonths,dx=1,dt=1):
 test();manifest=[]
 coarse,wind=load(Y/'ocean.npz')
 os.chdir(Y)
 try:w,_=stokes()
 finally:os.chdir(here)
 first=ocean(nmonths,dx,dt,manifest)
 tag=f'{nmonths}-{dx}-{dt}';save('manifest'+tag,'file url bytes sha256 reference',manifest)
 sites=origins();n=4096;prior=rows('old.csv')
 def simulate(case):
  name,limit,settings=case
  seed=settings.get('seed',370732)
  rng=np.random.default_rng(seed+7)
  angle=rng.uniform(-np.pi,np.pi,n);rad=np.sqrt(rng.random(n))*1e4/111195.0802335329
  out=[]
  for site,(x,y)in sites.items():
   xy=np.column_stack([x+rad*np.cos(angle)/np.cos(np.radians(y)),y+rad*np.sin(angle)])
   z=sim(first,coarse,wind,w,limit,xy,**settings)
   if name=='coarse':
    check=next(r for r in prior if r['site']==site and r['case']=='primary')
    assert [(z[:,4]<=r).sum()for r in (50,100,200)]+[(z[:,5]<=100).sum(),(z[:,6]<=100).sum(),(z[:,3]==1).sum(),(z[:,3]==2).sum()]==[int(check[k])for k in ('r50','r100','r200','early','late','exited','dry')]
   out.append(z)
  z=np.array(out);np.save('../raw/'+tag+'-'+name+'.npy',z)
  print(name,(z[:,:,4]<=100).sum(1),flush=True)
 if nmonths==13:
  cases=[('coarse',0,{})]+[('switch'+str(i),i,{})for i in (30,90,180,360)]
 elif nmonths==17:
  cases=[('base',509,{})]
  if (dx,dt)==(1,1):cases.extend([('replicate',509,dict(seed=6371)),('left10',509,dict(theta=10)),('zero',509,dict(theta=0)),('taper',509,dict(theta=25,low=-4)),('wave',509,dict(extra=0)),('3h',509,dict(h=.125))])
 else:raise ValueError
 with ThreadPoolExecutor(4)as pool:list(pool.map(simulate,cases))
here=Path.cwd()
if __name__=='__main__':run(*map(int,sys.argv[1:]))
