import os,sys
from pathlib import Path
sys.path.insert(0,str(Path(os.environ['MH_ROOT'])/'lightwind'))
from wind import *
from pyproj import Transformer
R=6356766.
P=1013.25*(216.65/288.15)**(9.80665/.0065/287.05287)*np.exp(-(h-11000)*9.80665/287.05287/216.65)
sea=(94.12879,5.36613)
back=Transformer.from_crs(4978,4979,always_xy=True)
def adjust(z):
 x0=e.xyz(*sea,0.);v=e.xyz(*light,h)-x0
 l=brentq(lambda r:back.transform(*(x0+v*r))[2]-z,0.,2.)
 return back.transform(*(x0+v*l))[:2]
def levels(w,t,x,y):
 with chdir(root/'routeweather'):fn,lev=a.field(w)
 assert list(lev[8:10])==[250.,200.] and 200<P<250
 raw=fn(np.column_stack([t,y,x]))
 return raw[:,8,:]*(1-q)+raw[:,9,:]*q
q=np.log(250/P)/np.log(250/200)
def metp(w,t,x,y,mode):
 if mode=='base':
  T,u,v,_=met(w,t,x,y)
  return T,u,v,t*0+h
 T,u,v,z=levels(w,t,x,y).T
 return T,u,v,R*z/(R-z)
def check():
 controls()
 rand=np.random.default_rng(8402)
 for w in ('R1','R2'):
  t,x,y=rand.uniform([-250,90,-38],[19000,94,5],(4096,3)).T
  d=levels(w,t,x,y)
  with chdir(root/'routeweather'):
   T,u,v,p=a.weather(w,t,x,y,d[:,-1])
   bad=a.weather(w,t,x,y,np.roll(d[:,-1],1))[-1]
  print('4096',w,'pressure recovery',max(abs(p-P)),'scrambled matches',sum(abs(bad-P)<1e-7),flush=True)
  assert max(abs(p-P))<1e-9 and np.max(abs(d[:,:3]-np.stack([T,u,v]).T))<1e-8 and min(abs(bad-P))>1e-7
 assert g.inv(*adjust(h),*light)[2]<.001
def runp(args):
 w,mode,kind,n=args
 X,Y=light
 if mode=='ray':
  for i in range(4):X,Y=adjust(metp(w,np.array([t0]),np.array([X]),np.array([Y]),mode)[3][0])
 lat=-np.arange(700,791)/20
 def closure(lon):
  H=metp(w,lat*0+t1,lon,lat,mode)[3]
  return e.timing(t1,lon,lat,H)-18400.
 lo,hi=lat*0+85,lat*0+100
 assert np.all(closure(lo)<0) and np.all(closure(hi)>0)
 for _ in range(40):
  lon=(lo+hi)/2;mask=closure(lon)<0
  lo=np.where(mask,lon,lo);hi=np.where(mask,hi,lon)
 assert np.max(abs(closure(lon)))<1e-6
 az,_,d=g.inv(lat*0+X,lat*0+Y,lon,lat)
 p=np.linspace(0.,1.,n+1)
 dist=d[:,None]*p
 x,y,z=g.fwd(dist*0+X,dist*0+Y,dist*0+az[:,None],dist,return_back_azimuth=False)
 time=t0+dist/d[:,None]*(t1-t0)
 u=(1-e.e2*np.sin(y*e.D)**2)**(-.5)
 N=e.earth*u;M=e.earth*(1-e.e2)*u**3
 for i in range(12):
  T,u,v,H=[b.reshape(x.shape)for b in metp(w,time.ravel(),x.ravel(),y.ravel(),mode)]
  sn=np.sin(z*e.D)*(1+H/N);cs=np.cos(z*e.D)*(1+H/M)
  hd=np.arctan2(sn,cs);fac=np.hypot(sn,cs)
  mult=np.sqrt(1.4*287.05287*T) if kind=='mach' else 1.
  S=(d/(t1-t0))/(np.mean(mult,axis=1) if kind=='mach' else 1.)
  for j in range(10):
   rate=inversion(u,v,hd,S[:,None]*mult)/fac
   new=t0+cumulative_trapezoid(1/rate,dist,initial=0,axis=1)
   err=new[:,-1]-t1
   if max(abs(err))<1e-7:break
   S*=1+err/(t1-t0)
  assert max(abs(err))<1e-7
  res=np.max(abs(new-time));time=new
  if res<1e-6:break
 assert res<1e-6
 l=np.array([np.interp(ts,t,d0) for t,d0 in zip(time,dist)])
 X1,Y1,_=g.fwd(l*0+X,l*0+Y,l*0+az[:,None],l)
 H1=metp(w,(l*0+ts).ravel(),X1.ravel(),Y1.ravel(),mode)[3].reshape(l.shape)
 delay=e.timing(ts,X1,Y1,H1)-np.r_[e.delays,18040]
 return [dict(w=w,mode=mode,kind=kind,n=n,lat=yy,lon=lon[i],origin_x=X,origin_y=Y,move_m=g.inv(*light,X,Y)[2],start_m=H[i,0],end_m=H[i,-1],value=S[i] if kind=='mach' else S[i]/e.K,max_delay=max(abs(delay[i])),**{'d'+str(j):z for j,z in enumerate(delay[i])})for i,yy in enumerate(lat)]
if __name__=='__main__':
 check()
 args=[(w,m,k,n)for w in ('R1','R2')for m in ('base','fixed','ray')for k in ('tas','mach')for n in (240,960)]
 with ProcessPoolExecutor(3)as pool:rows=sum(pool.map(runp,args),[])
 e.write('results',rows)
 old={(r['weather'],r['kind'],float(r['lat']),int(r['n'])):float(r['max_delay']) for r in e.read(root/'lightwind'/'wind.csv')}
 assert max(abs(old[r['w'],r['kind'],r['lat'],r['n']]-r['max_delay']) for r in rows if r['mode']=='base')<1e-5
 for w,m,k,n in args[::2]:
  a1,a2=[[r for r in rows if (r['w'],r['mode'],r['kind'],r['n'])==(w,m,k,nn)]for nn in (240,960)]
  assert max(abs(r['max_delay']-s['max_delay']) for r,s in zip(a1,a2))<.01
  assert all((r['max_delay']<=58)==(s['max_delay']<=58)for r,s in zip(a1,a2))
  print(w,m,k,'29',sum(r['max_delay']<=29 for r in a2),'58',[r['lat'] for r in a2 if r['max_delay']<=58],'37.75',*[round(float(a2[55][f]),4)for f in ('max_delay','move_m','start_m','end_m','lon','value')])
