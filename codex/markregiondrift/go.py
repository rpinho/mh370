from pathlib import Path
import os,sys
root=Path.cwd()
src=Path('../../flaparrival/src').resolve()
sys.path.insert(0,str(src))
os.chdir(src)
import transfer as f
os.chdir(root)
sys.path.insert(0,str(Path('../../markstriptest/src').resolve()))
from score import g,r,np,dist,B,write
from concurrent.futures import ThreadPoolExecutor
import hashlib
def origins():
 slope,vis,strip,outline,near=np.load('../../markalltiles/src/terrain.npy').astype(float)
 pod=lambda q,maxp,mid,soft:q*maxp/(1+np.exp((np.nan_to_num(slope)-mid)/soft))
 survive=(1-pod(vis,.9,15,3.5))*(1-pod(near,.90,18,4))
 pre=g.score(g.A,B['short'],like=np.ones_like(g.L))[0]
 weights={'strip':pre*(survive*(1-pod(strip,.85,18,4))).mean(2),'outline':pre*(survive*(1-pod(outline,.85,18,4))).mean(2),'uniform':np.ones_like(g.L)}
 res={}
 for name,q in weights.items():
  for region,ix in [('south',2),('north',3)]:
   m=dist[ix]<=100
   w=g.normal(q[m])
   xy=np.c_[g.x[m],g.y[m]]
   res[name,region]=(w,xy)
   print(name,region,len(w),round(1/(w@w),2),np.round(w@xy,4),flush=True)
 return res
def load():
 os.chdir(src)
 f.test();manifest=[]
 coarse,wn=f.load(f.Y/'ocean.npz')
 z=np.load('../../flapwindqc/src/valid_508.npz')
 val=np.stack([z[k+'6']for k in 'uv'],axis=-1)
 wind=f.Grid(z['lon'],z['lat'],z['day6'],np.rint(val*10).astype('f')*.1)
 assert np.array_equal(wind.values[::2],wn.values[z['idx12']])
 os.chdir(f.Y);w,_=f.stokes();os.chdir(src)
 native=f.ocean(17,1,1,[],) 
 os.chdir(root)
 return {'native':native,'coarse':coarse},wind,w
def one(job):
 tag,law,prior,seed=job
 settings={'left20':dict(theta=20.),'left10':dict(theta=10.),'wave':dict(extra=0.)}[law]
 n=2048;u=(np.arange(n)+np.random.default_rng(seed+7).random(n))/n
 out=[]
 for region in ('south','north'):
  q,xy=source[prior,region]
  xx=xy[np.searchsorted(np.cumsum(q),u)]
  a=f.sim(currents[tag],currents['coarse'],wind,wave,509,xx,seed=seed,**settings)
  assert np.isfinite(a[:,4]).all()
  out.append([*job,region,n,*[(a[:,col]<=v).sum() for col,v in [(6,100),(4,50),(4,100),(4,200),(7,100)]],*(np.sum(a[:,3]==k)for k in (1,2)),np.sum((a[:,3]!=0)&(a[:,6]>100)),hashlib.sha256(a.tobytes()).hexdigest()])
 print(*job,out[0][6],out[1][6],flush=True)
 return out
if __name__=='__main__':
 source=origins()
 currents,wind,wave=load()
 jobs=[(tag,law,prior,i)for i in range(634101,634107)for tag in currents for law in ['left20','left10','wave']for prior in (['strip','outline','uniform']if law=='left20'else['strip'])]
 with ThreadPoolExecutor(4)as pool:results=[row for pair in pool.map(one,jobs)for row in pair]
 write('results','grid law prior seed region n late100 ever50 ever100 ever200 east100 exit dry censored sha256',results)
