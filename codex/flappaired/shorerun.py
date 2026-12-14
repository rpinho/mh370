from official import *
from concurrent.futures import ThreadPoolExecutor
import time
P=Path('../shore'+Path.cwd().name);P.mkdir(exist_ok=True)
raster=np.fromfile('../../flapcoastgeo/src/coast.bin',dtype='<f4').astype('d').reshape(1401,1961)
assert np.isfinite(raster).all() and abs(raster).max()<=200
# Build from the exact reference integrator. Only the capture gate changes.
src=Path('pair.c').read_text()
assert src.count('s[4]=r;break;')==1
fn="""
double offshore(const double *v,double y,double x) {
    double a=(x-17)*40,b=(y+37)*40;
    if(a<0||b<0||a>=1960||b>=1400)return 999;
    int i=(int)a,j=(int)b; a-=i;b-=j;v+=j*1961+i;
    return (1-b)*((1-a)*v[0]+a*v[1])+b*((1-a)*v[1961]+a*v[1962]);
}
"""
src=src.replace('void integrate(',fn+'void integrate(').replace('double beach){','double beach,const double *raster,double cut,double *hit){').replace('s[4]=r;break;','''double km=offshore(raster,yy,xx);
      if(km<=cut){hit[3*i]=km;hit[3*i+1]=yy;hit[3*i+2]=xx;s[4]=r;break;}''')
with tempfile.TemporaryDirectory(dir='.')as tmp:
 f=Path(tmp).resolve()/'shore.c';f.write_text(src)
 dest=f.with_suffix('.so')
 subprocess.run(['cc','-O3','-ffp-contract=off','-shared','-fPIC',f,'-lm','-o',dest],check=True)
 sh=ct.CDLL(str(dest))
 sh.integrate.argtypes=lib.integrate.argtypes+[ct.POINTER(D),D,ct.POINTER(D)];sh.integrate.restype=None
 sh.offshore.argtypes=[ct.POINTER(D),D,D];sh.offshore.restype=D
def check():
 rng=np.random.default_rng(12415)
 point=rng.uniform([-36.9,17.05],[-2.01,65.98],(16384,2))
 a=RegularGridInterpolator((np.linspace(-37,-2,1401),np.linspace(17,66,1961)),raster)(point)
 b=np.array([sh.offshore(ptr(raster),*p)for p in point])
 assert abs(a-b).max()<1e-8
 assert sh.offshore(ptr(raster),0,0)==999
 assert sh.offshore(ptr(raster),-21.12,55.5)<0
 assert sh.offshore(ptr(raster),-21.12,54.65)>40
 # Force an offshore capture, an inland capture and a just-outside event.
 n=8192;state=np.zeros((n,8));state[:,4]=-1;state[:,:2]=np.array([[-21.12,55.5],[-21.12,54.65],[-21.12,54.4]])[np.arange(n)%3]
 z=np.zeros((1,n,3));zero=grid(np.array([10.,130.]),np.array([-51.,10.]),np.zeros((12,2,2,2)))
 fields=(Grid*4)(zero,zero,zero,zero)
 for cut in [999,25]:
  v=state.copy();o=np.full((n,3),999.)
  sh.integrate(fields,0,1,n,ptr(v),ptr(z),ptr(boxes),.15,ptr(raster),cut,ptr(o))
  assert np.array_equal(v[:,4]==0,np.arange(n)%3<(2 if cut==999 else 1))
  assert np.array_equal(o[:,0]!=999,v[:,4]==0)
 print('16384 interpolation, 16384 forced events pass')
ga=np.loadtxt('crossarc.csv',skiprows=1,delimiter=',',usecols=(0,1,2,3))
assert np.max(abs(ga[:,2]-c.ARC_LONS))<1e-9
# Use the unshifted double and the exact serialized high values from arc.py.
# Even sub-mm numerical perturbations diverge at long durations.
high=np.loadtxt("geometry.csv",skiprows=1,delimiter=",")[:,3]
assert max(abs(high-ga[:,3]))<1e-9
ga[:,2]=c.ARC_LONS
ga[:,3]=high
tests=[(axis,cut)for axis in [2,1,3]for cut in [999,25,10,50]]
def job(q):
 seed,k,j=q
 a,d=prepare(64101+seed,k,j,500)
 events=[];points=[]
 for axis,cut in tests:
  b=a.copy();b[:,1]+=ga[j,axis]-c.ARC_LONS[j]
  ev=[];hit=[]
  for model in [0,1]:
   v=b.copy();o=np.full((500,3),999.)
   sh.integrate(variants['dry'],model,len(d),len(b),ptr(v),ptr(d),ptr(boxes),.15,ptr(raster),cut,ptr(o))
   keep=(v[:,4]>=0)&(v[:,4]<7)
   assert np.array_equal(keep,o[:,0]!=999)
   assert (o[keep,0]<=cut).all() and np.array_equal(o[keep,1:],v[keep,:2])
   ev.append(v[:,4:]);hit.append(o)
  events.append(ev);points.append(hit)
 return np.array(events,'i2'),np.array(points,'f4')
if __name__=='__main__':
 check();start=time.time()
 with ThreadPoolExecutor(6)as ex:
  for seed in range(16):
   batch=list(ex.map(job,[(seed,k,j)for k in range(3)for j in range(31)]))
   def array(ix):return np.array([r[ix]for r in batch]).reshape(3,31,len(tests),2,500,-1).transpose(3,2,0,1,4,5)
   a=array(0);points=array(1)
   base=np.load(f'../arcsrc/seed{seed}.npy')
   assert np.array_equal(a[:,0],base[:,0]) and np.array_equal(a[:,8],base[:,2])
   for code,data in [('event',a),('hit',points)]:
    p=P/f'{code}{seed}.npy';np.save(p,data)
   print(seed,round(time.time()-start,1),flush=True)
