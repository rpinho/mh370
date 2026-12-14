import numpy as np,csv,math
from scipy.interpolate import CubicHermiteSpline
from scipy.optimize import least_squares
from scipy.integrate import solve_ivp
from pyproj import Geod,Transformer
g=Geod(ellps='WGS84');xyz=Transformer.from_crs(4979,4978,always_xy=True)
rad=np.pi/180;K=1852/3600;C=299792458.
sat=CubicHermiteSpline([-2100,2400,6000,9600,13200,18600],
 np.array([[18136700,38071800,1148500],[18145100,38067000,1206300],[18152100,38064000,1159700],[18159500,38061300,1033800],[18167200,38058300,837200],[18177500,38051700,440000]]),
 [[1.88,-1.17,26.90],[1.89,-.92,-1.48],[2,-.77,-24.22],[2.12,-.76,-45.31],[2.11,-.96,-63.31],[1.60,-1.51,-81.88]])
perth=np.array([-2368800,4881100,-3342000]);ideal=42164000*np.array([math.cos(64.5*rad),math.sin(64.5*rad),0])
start=-1914.;x0=95.7581;y0=7.1558;light=-263.;turn=-1401.;dt=214.
hours=np.array([2462.906,6064.904,9686.905,13281.906]);hto=np.array([11500,11740,12780,14540])
calls=[row for row in csv.DictReader(open('classes.csv'))if row['utc'].startswith('18:')]
def timestamp(s):
 h,m,t=s.split(':');return (int(h)-19)*3600+int(m)*60+float(t)
call=np.array([timestamp(r['utc'])for r in calls])
fobs=np.array([int(r['hz'])for r in calls]);cm=np.array([r['kind']=='Report'for r in calls])
norm=lambda v:np.linalg.norm(v,axis=-1)
def timing(t,x,y,h):
 return (norm(sat(t)-np.array(xyz.transform(x,y,h)).T)+norm(sat(t)-perth))*2e6/C-495679.
def dop(t,x,y,h,v,a,afc):
 p=np.array(xyz.transform(x,y,h)).T;nom=np.array(xyz.transform(x,y,h*0)).T
 u=v*K*np.sin(rad*a);w=v*K*np.cos(rad*a)
 X=rad*x;Y=rad*y
 vel=np.array([-u*np.sin(X)-w*np.cos(X)*np.sin(Y),u*np.cos(X)-w*np.sin(X)*np.sin(Y),w*np.cos(Y)]).T
 def phi(z):
  s=sat(t+z)
  return (1646652500*(norm(s-p-vel*z)-norm(ideal-nom-vel*z))+3615152500*norm(s-perth))/C
 f=150+afc-(phi(.1)-phi(-.1))/.2
 s=sat(t);ds=sat(t,1)
 def dr(q,d):return (q*d).sum(1)/norm(q)
 check=150+afc-(1646652500*(dr(s-p,ds-vel)-dr(ideal-nom,-vel))+3615152500*dr(s-perth,ds))/C
 assert np.max(abs(f-check))<1e-4
 return f
def velocity(t,p):
 v0,v1,end,b,smooth=p
 u=np.clip((t-b)/dt,0.,1.)
 if smooth:u=u*u*(3-2*u)
 return v0+(v1-v0)*u,296+(end-296)*u
def walk(t,p,h,n=65):
 cuts=np.unique(np.r_[start,np.linspace(p[3],p[3]+dt,n),t,np.linspace(start,max(t),n)])
 mid=(cuts[:-1]+cuts[1:])*.5;v,a=velocity(mid,p);ds=v*K*np.diff(cuts)
 e=ds*np.sin(rad*a);u=ds*np.cos(rad*a)
 y=np.r_[0.,np.cumsum(u/6371000.)]+y0*rad
 E=1-(1-1/298.257223563)**2
 for _ in range(3):
  m=(y[1:]+y[:-1])/2.;N=6378137/np.sqrt(1-E*np.sin(m)**2)
  y=np.r_[0.,np.cumsum(u/(N**3/6378137**2*(1-E)+h))]+y0*rad
 x=np.r_[0.,np.cumsum(e/np.cos(m)/(N+h))]+x0*rad
 idx=np.searchsorted(cuts,t)
 return x[idx]/rad,y[idx]/rad
def fit(site,h,constant,smooth):
 def pars(b):
  s,d,x=b
  return (s,s if constant else d,x,d if constant else turn,smooth)
 def cost(b):
  p=pars(b)
  x,y=walk([light,hours[0]],p,h)
  return [(x[0]-site[0])*111.,(y[0]-site[1])*111.,(timing(hours[0],x[1],y[1],h)-11500.)/5]
 q=least_squares(cost,[485.,turn if constant else 455.,184.],bounds=([240.,start+10 if constant else 240.,120.],[720.,light-dt if constant else 720.,245.]),x_scale=[100,300,30],ftol=1e-10,gtol=1e-9,xtol=1e-10)
 assert q.success
 return pars(q.x),norm(q.fun)
def route(t,p,h):
 def fn(time,q):
  x,y=q
  v,a=velocity(time,p);k=1-(6356752.314245/6378137)**2
  R=6378137/math.sqrt(1-k*math.sin(y)**2)
  return v*K*math.sin(a*rad)/math.cos(y)/(R+h),v*K*math.cos(a*rad)/(R**3/6378137**2*(1-k)+h)
 sol=solve_ivp(fn,(start,max(t)),np.r_[x0,y0]*rad,dense_output=True,method='DOP853',max_step=60.,atol=1e-13,rtol=1e-11)
 assert sol.success
 return sol.sol(t)/rad
def emit(path,rows):
 with open(path+'.csv','w')as f:
  w=csv.DictWriter(f,list(rows[0]),lineterminator='\n');w.writeheader()
  for r in rows:w.writerow({k:format(v,'.10g')if isinstance(v,(float,np.floating))else v for k,v in r.items()})
def controls():
 rng=np.random.default_rng(208755);n=4096
 x=rng.uniform(92,96,n);y=rng.uniform(-1,8,n);t=rng.uniform(-1800,3000,n);h=rng.uniform(9000,13000,n);v=rng.uniform(390,540,n);a=rng.uniform(150,320,n)
 f=dop(t,x,y,h,v,a,8)
 assert sum(abs(f-f[rng.permutation(n)])<.001)<5
 # Light geolocation and direct timing sign.
 b=timing(t,x,y,h);P=norm(sat(t)-np.array(xyz.transform(x,y,h)).T)
 Q=(b+495679)*C/2e6-norm(sat(t)-perth)
 assert max(abs(P-Q))<1e-5 and sum(abs(P-Q[rng.permutation(n)])<1.)<10
 theta=rng.uniform(0,360,n);dist=rng.uniform(1000,60000,n);xx,yy,_=g.fwd(x,y,theta,dist)
 assert max(abs(g.inv(x,y,xx,yy)[2]-dist))<1.e-6
 assert sum(abs(g.inv(x,y,xx[rng.permutation(n)],yy)[2]-dist)<1.)<20
 print('4096 controls passed')
def test(tag,site,h,constant,smooth):
 p,res=fit(site,h,constant,smooth)
 t=np.r_[-1914.096,-1905.096,call,light,hours]
 x,y=route(t,p,h);v,a=velocity(t,p)
 H=np.full_like(x,h)
 T=timing(t,x,y,H)
 F=dop(t,x,y,H,v,a,np.r_[9,9,call*0+8,0,-1,-1,-18,-29])
 off=F[2:-5]-fobs;early=T[:2]-[12500,12480]
 E=T[-4:]-hto;D=F[-4:]-[111,141,168,204]
 gap=g.inv(x[-5],y[-5],*site)[2]
 rates=(296-p[2])/dt*(1.5 if smooth else 1)
 dt0=max(abs(early));fo=max(abs(F[:2]-[144,143]))
 speeds=min(p[:2])>=390 and max(p[:2])<=540 and rates<1.5
 ok=gap<50 and speeds and max(dt0,abs(E[0]))<=29 and max(abs(off[0]),fo,abs(D[0]))<=7
 return dict(tag=tag,lon=site[0],lat=site[1],alt=h,constant=constant,smooth=smooth,in_kts=p[0],out_kts=p[1],after=p[2],start=p[3],peak_rate=rates,solver=res,gap_m=gap,first_us=early[0],second_us=early[1],first_hz=F[0]-144,second_hz=F[1]-143,callfirst=off[0],calllast=off[-1],status_max=max(abs(off[cm])),call_max=max(abs(off)),**{'t'+k:r for k,r in zip(('1941','2041','2141','2241'),E)},**{'f'+k:r for k,r in zip(('1941','2041','2141','2241'),D)},speed=int(speeds),passes=int(ok))
def run():
 controls()
 site=(94.2124,5.3539);hh=11582.4;raw=(94.1292,5.3686)
 az,_,d=g.inv(*raw,*site);print('projected distance',d,'az',az)
 cases=[('reported',site,hh),('uncorrected',raw,hh)]
 for feet in [30000,34000,40000,42000]:cases.append((str(feet),g.fwd(*raw,az,d*feet/38000.)[:2],feet*.3048))
 for km in [20,40]:
  for deg in range(0,360,45):
   cases.append((f'{km}km_{deg}',g.fwd(*site,deg,km*1000)[:2],hh))
 out=[]
 for tag,q,h in cases:
  for c in (0,1):
   for s in (0,1):
    row=test(tag,q,h,c,s);out.append(row)
    if tag=='reported':print(row,flush=True)
 emit('routes',out)
if __name__=='__main__':run()
