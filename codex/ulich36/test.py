import json,numpy as np,csv
from pyproj import Geod,Transformer
from scipy.optimize import brentq,minimize_scalar
from scipy.interpolate import CubicHermiteSpline
from pathlib import Path
data=json.load(open('trace.json'));line=data['line']
g=Geod(ellps='WGS84');xyz=Transformer.from_crs(4979,4978,always_xy=True)
h=38000*.3048;turn=line[9][1:];marker=line[11][1:];raw=(94.1292,5.3686);plane=(94.2124,5.3539)
sec=np.array([-2100.,2400.,6000.,9600.,13200.,18600.,19200.])
P=np.array([[18136700,38071800,1148500],[18145100,38067000,1206300],[18152100,38064000,1159700],[18159500,38061300,1033800],[18167200,38058300,837200],[18177500,38051700,440000],[18178400,38050800,390500]])
V=np.array([[1.88,-1.17,26.90],[1.89,-.92,-1.48],[2,-.77,-24.22],[2.12,-.76,-45.31],[2.11,-.96,-63.31],[1.60,-1.51,-81.88],[1.50,-1.58,-83.21]])
sat=CubicHermiteSpline(sec,P,V)
t0=-263.;t1=19169.416;K=1852/3600
hours=[2462.906,6064.904,9686.905,13281.906,18659.928]
bto=[11500,11740,12780,14540,18040]
perth=np.array([-2368800,4881100,-3342000]);C=299792458.
def norm(v):return np.linalg.norm(v,axis=-1)
def tof(t,x,y):
 p=np.array(xyz.transform(x,y,np.zeros_like(x)+h)).T
 return (norm(sat(t)-p)+norm(sat(t)-perth))*2.e6/C-495679
def tests():
 n=4096;rng=np.random.default_rng(3942)
 x=rng.uniform(85.,100.,n);y=rng.uniform(-40,10,n);t=rng.uniform(-2000,19175,n)
 d=rng.uniform(1000,5200000,n);a=rng.uniform(-180,180,n)
 u,v,_=g.fwd(x,y,a,d);q,_,dist=g.inv(x,y,u,v)
 assert max(abs(q-a))<1.e-7 and max(abs(d-dist))<1e-6
 assert sum(abs(dist-d[rng.permutation(n)])<1.)<10
 i=np.searchsorted(sec,t)-1;lag=(sec[i+1]-sec[i])[:,None];z=(t-sec[i])[:,None]/lag
 s=(1-z)**2*((1+2*z)*P[i]+z*lag*V[i])+z**2*((3-2*z)*P[i+1]+(z-1)*lag*V[i+1])
 aa,bb=np.radians([x,y]);N=6378137/np.sqrt(1-.00669437999014132*np.sin(bb)**2)
 receiver=np.column_stack(((N+h)*np.cos(bb)*np.cos(aa),(N+h)*np.cos(bb)*np.sin(aa),(N*(1-.00669437999014132)+h)*np.sin(bb)))
 want=(norm(s-receiver)+norm(s-perth))*2e6/C-495679
 assert max(abs(want-tof(t,x,y)))<.0001 and sum(abs(want-tof(t,x,y)[rng.permutation(n)])<.01)<10
 # Recover distances from the synthetic timings on near-southerly monotone sections.
 a=rng.uniform(178,187,n);x=rng.uniform(93,95,n);y=rng.uniform(5,6,n);true=rng.uniform(1800000.,4900000.,n)
 def delay(d):
  u,v,_=g.fwd(x,y,a,d)
  return tof(t,u,v)
 want=delay(true);lo=np.full(n,1700000.);hi=np.full(n,5100000.)
 assert (delay(lo)<want).all() and (delay(hi)>want).all()
 for j in range(34):
  m=(lo+hi)/2;sel=delay(m)<want;lo=np.where(sel,m,lo);hi=np.where(sel,hi,m)
 assert max(abs(lo-true))<.001
 assert sum(abs(lo-true[rng.permutation(n)])<10.)<10
 print('4096 injected geodesic, timing and inversion cases passed')
def out(name,rows):
 with open(name+'.csv','w')as f:
  w=csv.DictWriter(f,list(rows[0]),lineterminator='\n');w.writeheader()
  for r in rows:w.writerow({k:format(v,'.10g')if isinstance(v,(float,np.floating))else v for k,v in r.items()})
def path(start,end):
 a,_,d=g.inv(*start,*end);return a%360,d
def trace():
 r=[]
 for tag,x in [('map',marker),('raw',raw),('plane',plane)]:
  a,d=path(turn,x)
  closest=minimize_scalar(lambda u:path(g.fwd(*turn,186.,u)[:2],x)[1],bounds=(0.,300000.),method="bounded").x
  miss=path(g.fwd(*turn,186.,closest)[:2],x)[1]
  r.append(dict(tag=tag,turn_az=a,distance_m=d,speed_kt=d/924/K,miss186_m=miss,marker_m=path(marker,x)[1]))
  print(r[-1])
 out('trace',r)
 p=[i[1:]for i in line[2:7]];a,d=np.asarray([path(i,j)for i,j in zip(p,p[1:])]).T
 D=np.r_[0.,np.cumsum(d)]
 rows=[]
 for t,value in [(-1976.095,12560),(-1975.595,12520),(-1971.596,12520),(-1914.096,12500),(-1905.096,12480)]:
  for variant in ['polyline','direct']:
   frac=(t+2132)/731
   if variant=='polyline':
    j=np.searchsorted(D,frac*D[-1])-1
    x,y=g.fwd(*p[j],a[j],frac*D[-1]-D[j])[:2]
   else:
    b,v=path(p[0],p[-1]);x,y=g.fwd(*p[0],b,frac*v)[:2]
   rows.append(dict(time=t,geometry=variant,x=x,y=y,logged=value,residual_us=tof(t,x,y)-value))
   print(rows[-1])
 out('early',rows)
def testpath(tag,origin,kind,end):
 a,d=path(origin,end)
 def point(q):return g.fwd(*origin,a,q)[:2]
 def delta(t,v,q):return tof(t,*point(q))-v
 ts=hours+[t1];obs=bto+[18400]
 dif=[delta(t,v,(t-t0)/(t1-t0)*d)for t,v in zip(ts,obs)]
 vals=[dict(source=tag,kind=kind,end_x=end[0],end_y=end[1],speed_kt=d/(t1-t0)/K,initial=a,**dict(zip(('t1941','t2041','t2141','t2241','t0011','t0019'),dif)))]
 rows=[]
 for t,v in zip(ts,obs):
  sigma=29 if t!=t1 else 63
  endq=d+400000.
  a0=minimize_scalar(lambda q:delta(t,v,q),bounds=(0.,endq),method='bounded').x
  # Independent monotonicity checks on each branch, including the first delay minimum.
  grid=np.linspace(0.,endq,201)
  gx,gy,_=g.fwd(np.full_like(grid,origin[0]),np.full_like(grid,origin[1]),np.full_like(grid,a),grid)
  val=tof(np.full_like(grid,t),gx,gy)-v
  assert min(np.diff(val,n=2))>0
  assert abs(grid[np.argmin(val)]-a0)<grid[1]
  mn=delta(t,v,a0);count=0
  for name,l,u in [('near',0.,a0),('far',a0,endq)]:
   def inv(q,t=t):
    if name=='near':return brentq(lambda w:delta(t,v+q,w),0.,a0)
    return brentq(lambda w:delta(t,v+q,w),a0,endq)
   low=max(-sigma,mn+1.e-7);high=min(sigma,delta(t,v,l if name=='near' else u))
   if low>high:continue
   lo,hi=sorted([inv(low),inv(high)])
   kt=lambda w:w/(t-t0)/K
   centre=kt(inv(0.))if low<=0<=high else ''
   rows.append(dict(source=tag,kind=kind,end_y=end[1],t=t,branch=name,minimum_us=mn,mean_kt=centre,low_kt=kt(lo),high_kt=kt(hi),broad_pass=int(kt(lo)<=540 and kt(hi)>=390)))
   count+=1
  if not count: rows.append(dict(source=tag,kind=kind,end_y=end[1],t=t,branch='none',minimum_us=mn,mean_kt='',low_kt='',high_kt='',broad_pass=0))
 return vals,rows
def run():
 tests();trace()
 ends=[('map',data['end'])]+[('calculated',(brentq(lambda x:tof(t1,x,y)-18400.,72.,106.),y))for y in np.arange(-33.,-40.1,-.5)]
 r=[];s=[]
 for kind,end in ends:
  for tag,origin in [('corrected',plane),('apparent',raw)]:
   a,b=testpath(tag,origin,kind,end);r+=a;s+=b
 out('lines',r);out('speeds',s)
 assert {z['branch']for z in s if z['source']=='corrected' and z['end_y']==-37.5 and z['kind']=='calculated' and z['t']==hours[0]}=={'near','far'}
 assert any(z['branch']=='none'for z in s)
if __name__=='__main__':run()
