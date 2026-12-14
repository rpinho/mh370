from westtracks import *
from scipy.ndimage import distance_transform_edt as edt
import datetime as dt
p=Path('../../flapdaily/src/windows.npz');z=np.load(p)
lo=z['lower'];hi=z['upper'];known=lo>=1
assert np.array_equal(known,hi>=1)and (lo<=hi).all()
assert (hi[known]>lo[known]).all() and known.sum()==3014
lobe=(lo==4)&(hi==5)&(z['lat'][:,None]<-34.5)
assert lobe.sum()==460 and (lobe&z['contrad']).sum()==0
def ix(x,y):
 j=np.floor((x-85)*20).astype(int);i=np.floor((-32-y)*20).astype(int)
 out=(j<0)|(j>=300)|(i<0)|(i>=180)
 return np.clip(i,0,179),np.clip(j,0,299),out
x,y=np.meshgrid(z['lon'],z['lat']);i,j,h=ix(x,y)
assert np.array_equal(lobe[i,j],lobe) and not h.any()
rng=np.random.default_rng(788)
for flag in (False,True):
 i,j=np.where(lobe==flag);t=rng.integers(len(i),size=4096)
 a,b,u=ix(x[i[t],j[t]]+rng.uniform(-.024,.024,4096),y[i[t],j[t]]+rng.uniform(-.024,.024,4096))
 assert (lobe[a,b]==flag).all() and not u.any()
radii=[-35,-15,0,15,35]
dist=edt(~lobe,sampling=(5.55,4.55))-edt(lobe,sampling=(5.55,4.55))
epoch=dt.datetime(2014,3,8,0,20,tzinfo=dt.timezone.utc)
stamps=np.arange(117)/4+1/72
def labels(zone,offset):
 day=np.floor(stamps+zone/24).astype(int)-19-offset
 check=[((epoch+dt.timedelta(hours=i*6+zone)).date()-dt.date(2014,3,27)).days-offset for i in range(len(day))]
 assert np.array_equal(day,check)
 m=np.where((day>=1)&(day<=6))[0]
 assert len(m)==24
 return m,day[m,None]
times={(zone,off):labels(zone,off)for zone in [0,8,11] for off in [-1,0,1]}
coarse,wind=load(Y/'ocean.npz')
os.chdir(Y)
try:w,_=stokes()
finally:os.chdir(here)
fine=ocean(2,1,1,[])
def solve(job):
 tag,field,case=job
 wc,frac,seed=settings[case];rng=np.random.default_rng(seed+1)
 angle=rng.uniform(-180,180,n);radius=np.sqrt(rng.uniform(size=n))*10000
 path=tag+'-'+case;air=np.load(folder/(path+'.npz'))['air']
 outrows=[]
 for i,(name,(x,y))in enumerate(locations.items()):
  src=np.stack(G.fwd(np.full(n,x),np.full(n,y),angle,radius)[:2],axis=1)
  for shift in [0,6,-6]:
   g=Grid(wind.x0+np.arange(wind.nx)*wind.dx,wind.y0+np.arange(wind.ny)*wind.dy,wind.tx+shift/24,wind.values)
   out=np.zeros((n,4));out[:,:2]=src
   values=np.full((117,n,2),np.nan,np.float32)
   native.track(values.ctypes.data_as(FP),field,g,w,wc,0,n,out.ctypes.data_as(DP),seed,1/72,116,.25,100,frac,0,0,0,0,1,0,None)
   assert np.isfinite(values).all()
   if shift==0:
    assert np.array_equal(values[36:53],air[:,i*n:(i+1)*n])
    base=values
   elif not frac:assert np.array_equal(base,values)
   a,b,h=ix(*values.astype(float).transpose(2,0,1))
   for (zone,off),(t,day)in times.items():
    inside=~h[t];aa=a[t];bb=b[t]
    ok=inside&known[aa,bb]
    window=ok&(lo[aa,bb]<=day)&(hi[aa,bb]>=day)
    active=inside&(day>=4)&(day<=5)
    rad=[(active&(dist[aa,bb]<=r)).any(0).sum()for r in radii]
    assert rad==sorted(rad)and rad[2]<=window.any(0).sum()
    outrows.append([path,name,shift,zone,off,n,(~inside).any(0).sum(),ok.any(0).sum(),window.any(0).sum(),*rad])
 return outrows
jobs=[(tag,f,c)for tag,f in [('coarse',coarse),('fine',fine)]for c in settings]
with ThreadPoolExecutor(5)as pool:data=list(pool.map(solve,jobs))
save('maptime','case site wind_shift zone delay n outside any_date in_window minus35 minus15 lobe plus15 plus35',[z for a in data for z in a])
print(hashlib.sha256(p.read_bytes()).hexdigest())
