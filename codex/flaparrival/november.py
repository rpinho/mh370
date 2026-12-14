from westtracks import *
import datetime as dt
names=['coarse','daily','spatial','native','half']
mid=(dt.date(2014,11,14)-dt.date(2014,3,8)).days
assert dt.date(2014,3,8)+dt.timedelta(days=mid+50)==dt.date(2015,1,3)
def calc(item):
 name,field,seed,windage,turn=item
 h=.125 if name=='half'else .25;k=int(.25/h)
 rng=np.random.default_rng(seed+1);angle=rng.uniform(-180,180,n);radius=np.sqrt(rng.uniform(size=n))*10000
 result=[]
 for i,(label,(x,y))in enumerate(list(locations.items())[:2]):
  src=np.stack(G.fwd(np.full(n,x),np.full(n,y),angle,radius)[:2],axis=1)
  out=np.zeros((n,4));out[:,:2]=src
  steps=(mid+51)*4*k;t=1/72
  values=np.full((steps+1,n,2),np.nan,np.float32)
  native.track(values.ctypes.data_as(FP),field,wind,w,0,0,n,out.ctypes.data_as(DP),seed,t,steps,h,100,windage,turn,0,0,0,1,0,None)
  z=values[::k][(mid-50)*4:-1];assert len(z)==404
  tx,ty=z.transpose(2,0,1)
  ok=(tx>=110)&(ty>=-35)&(ty<=-20)
  stop=(np.arange(404)[:,None]*.25+mid-50>=out[:,2])&(out[:,3]==2)
  stop&=(out[:,0]>=110)&(out[:,1]>=-35)&(out[:,1]<=-20)
  exits=(np.arange(404)[:,None]*.25+mid-50>=out[:,2])&(out[:,3]==1)
  assert not (ok&stop).any()and not (ok&exits).any()
  retained=ok|stop
  result.append([name,seed,label,windage,turn,ok.mean(),retained.mean(),retained.any(0).mean(),retained[200:204].mean(),(retained|exits).mean(),(retained|exits).any(0).mean(),exits.any(0).mean(),(out[:,3]==2).mean()])
 print(name,seed,windage,turn,result[0][6],result[1][6],flush=True)
 return result
if __name__=='__main__':
 coarse,wind=load(Y/'ocean.npz')
 w=wind
 fields=[coarse]+[ocean(11,dx,dtstep,[])for dx,dtstep in [(4,1),(1,3),(1,1)]]
 fields.append(fields[-1])
 jobs=[(label,f,seed,.012,0)for seed in range(71311,71323) for label,f in zip(names,fields)]
 jobs.extend([(names[ix],fields[ix],seed,s,a)for seed in range(8010,8014) for ix in (0,3)for s,a in ((.006,0),(.018,0),(.012,20),(.012,-20))])
 with ThreadPoolExecutor(5)as pool:table=[r for z in pool.map(calc,jobs)for r in z]
 save('november','grid seed site windage turn water retained ever center upper maxever exit dry',table)
