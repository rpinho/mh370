from westtracks import *
from coast import build,project
import datetime as dt
T=Path('../../flapwest/src')
seeds=list(range(71311,71323))
dates=[(dt.date(2014,m,1)-dt.date(2014,3,8)).days*4 for m in range(8,13)]+[1200]
names=['coarse','daily','spatial','native','half']
def calc(item):
 name,field,seed=item
 h=.125 if name=='half'else .25
 k=int(.25/h)
 rng=np.random.default_rng(seed+1);angle=rng.uniform(-180,180,n);radius=np.sqrt(rng.uniform(size=n))*10000
 result=[]
 for i,(label,(x,y))in enumerate(list(locations.items())[:2]):
  src=np.stack(G.fwd(np.full(n,x),np.full(n,y),angle,radius)[:2],axis=1)
  out=np.zeros((n,4));out[:,:2]=src
  steps=1200*k;t=1/72
  values=np.full((steps+1,n,2),np.nan,np.float32)
  native.track(values.ctypes.data_as(FP),field,wind,w,1,0,n,out.ctypes.data_as(DP),seed,t,steps,h,100,0,0,0,0,0,1,0,None)
  z=values[::k]
  tx,ty=z.transpose(2,0,1)
  d,j=np.where((tx>=111.5)&(tx<=122)&(ty>=-36)&(ty<=-18)&(np.arange(1201)[:,None]<=1080))
  r=tree.query(project(z[d,j]),distance_upper_bound=101)[0]
  mins=np.full(n,np.inf);np.minimum.at(mins,j,r)
  hit=mins<=50
  cens=(out[:,3]>0)&(out[:,2]<=270)&~hit
  rec=[name,seed,label,(mins<=49.3).sum(),hit.sum(),(mins<=50.7).sum(),cens.sum()]
  ok=(tx>=110)&(ty>=-35)&(ty<=-20)
  stop=(np.arange(1201)[:,None]>=out[:,2]*4)&(out[:,3]==2)
  stop&=(out[:,0]>=110)&(out[:,1]>=-35)&(out[:,1]<=-20)
  exits=(np.arange(1201)[:,None]>=out[:,2]*4)&(out[:,3]==1)
  for a,b in zip(dates,dates[1:]):
   rec.extend([ok[a].sum(),(ok[a]|stop[a]).sum(),round((ok[a:b]|stop[a:b]).sum(1).mean(),5),exits[b-1].sum()])
  result.append(rec)
 print(name,seed,result[0][4],result[1][4],flush=True)
 return result
if __name__=='__main__':
 parts=np.load(T/'pts.npy')[:np.load(T/'lengths.npy')[0]]
 tree,_=build([parts])
 coarse,wind=load(Y/'ocean.npz')
 os.chdir(Y)
 try:w,_=stokes()
 finally:os.chdir(here)
 fields=[coarse]+[ocean(11,dx,dtstep,[])for dx,dtstep in [(4,1),(1,3),(1,1)]]
 fields.append(fields[-1])
 jobs=[(label,f,seed)for seed in seeds for label,f in zip(names,fields)]
 with ThreadPoolExecutor(5)as pool:
  table=[r for z in pool.map(calc,jobs)for r in z]
 save('factor','grid seed site lower hit upper censored '+' '.join(f'{s}{i}'for i in range(8,13)for s in ['water','held','average','exits']),table)
