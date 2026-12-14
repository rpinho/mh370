from official import *
from concurrent.futures import ThreadPoolExecutor
import time
P=Path('../contact'+Path.cwd().name);P.mkdir(exist_ok=True)
ga=np.loadtxt('crossarc.csv',skiprows=1,delimiter=',',usecols=1)
s=Path('pair.c').read_text()
a=s.index('   if(!wet ||');b=s.index('   if(exit',a)
s='#include "coast_hit.h"\n'+s[:a]+'''   double f=coast_hit(x,y,xx,yy);
   if(isnan(f))s[4]=9;
   if(isfinite(f)){
    if(p[2]<beach){
     xx=x+f*(xx-x);yy=y+f*(yy-y);
     s[4]=8;
     for(int r=0;r<7;r++){
      const double *bb=box+r*4;
      if(yy>=bb[0] && yy<=bb[1] && xx>=bb[2] && xx<=bb[3]){
       s[4]=r;break;
      }
     }
    }else wet=0;
   }
'''+s[b:]
base=Path('../../flapsegment/src').resolve()
with tempfile.TemporaryDirectory(dir='.')as tmp:
 file=Path(tmp).resolve()/'segment.c';file.write_text(s);dest=file.with_suffix('.so')
 subprocess.run(['cc','-O3','-ffp-contract=off','-shared','-fPIC','-I',base,file,base/'coast.c','-lm','-o',dest],check=True)
 seg=ct.CDLL(str(dest))
 seg.coast_init.argtypes=[ct.c_char_p]
 assert seg.coast_init(b'../../flapcoastgeo/src/shore.bin')==0
 seg.integrate.argtypes=lib.integrate.argtypes;seg.integrate.restype=None
def advect(fields,model,b,d,p):
 v=b.copy();seg.integrate(fields,model,len(d),len(b),ptr(v),ptr(d),ptr(boxes),p)
 assert np.isfinite(v).all() and np.all((v[:,4]>=-1)&(v[:,4]<=8))
 return v
def check():
 n=4096;g=np.random.default_rng(2273)
 a=np.zeros((n,8));a[:,4]=-1;a[:,1]=54.56;a[:,0]=g.uniform(-21.18,-21.08,n)
 def f(u):
  v=np.zeros((12,2,2,2));v[...,0]=u
  return grid(np.array([10.,130.]),np.array([-51.,10.]),v)
 z=f(0);v=f(2.38)
 G=(Grid*4)(v,z,z,z)
 d=g.uniform(size=(1,n,3))
 hit=advect(G,0,a,d,1.)
 assert (hit[:,4]==0).all()and np.all((hit[:,1]>55)&(hit[:,1]<55.55))
 half=advect(G,0,a,d,.15);keep=d[0,:,2]<.15
 assert np.array_equal(half[keep],hit[keep])and (half[~keep,4]==-1).all()and np.array_equal(half[~keep,:2],a[~keep,:2])
 a[:,0]-=1
 assert (advect(G,0,a,d,1.)[:,4]==-1).all()
 print('4096 planted crossings, partial rolls and shifted paths each passed')
def job(q):
 seed,k,j=q
 a,d=prepare(64101+seed,k,j,500)
 a[:,1]+=ga[j]-c.ARC_LONS[j]
 out=np.array([[advect(variants['dry'],model,a,d,p)for p in [1.,.5,.15]]for model in [0,1]])
 return out
if __name__=='__main__':
 check();start=time.time()
 with ThreadPoolExecutor(6)as ex:
  for seed in range(16):
   a=np.array(list(ex.map(job,[(seed,k,j)for k in range(3)for j in range(31)]))).reshape(3,31,2,3,500,8).transpose(2,3,0,1,4,5)
   codes=a[...,4:].astype('i2')
   assert np.array_equal(codes,a[...,4:])
   first=codes[:,0,...,0]
   for q in [1,2]:
    other=codes[:,q,...,0]
    assert np.array_equal(codes[:,0][(first==-1)|(first==7)],codes[:,q][(first==-1)|(first==7)])
    assert (codes[:,0,...,1]<=codes[:,q,...,1]).all()
   np.save(P/f'event{seed}.npy',codes)
   np.save(P/f'position{seed}.npy',a[...,:2].astype('f4'))
   print(seed,round(time.time()-start,1),flush=True)
