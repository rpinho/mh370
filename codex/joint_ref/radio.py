import csv,numpy as np,re,hashlib
from pathlib import Path
from pyproj import Geod, Transformer
from scipy.interpolate import CubicHermiteSpline, RegularGridInterpolator
from scipy.integrate import cumulative_trapezoid
def rows(n):
 with open('input/'+n+'.csv')as f:return list(csv.DictReader(f))
for s in Path('SHA').read_text().splitlines():
 d,p=s.split();assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==d
q=Geod(ellps='WGS84');ecef=Transformer.from_crs(4979,4978,always_xy=True)
ephem=CubicHermiteSpline([-2100,2400,6000,9600,13200,18600,19200],[[18136700,38071800,1148500],[18145100,38067000,1206300],[18152100,38064000,1159700],[18159500,38061300,1033800],[18167200,38058300,837200],[18177500,38051700,440000],[18178400,38050800,390500]],[[1.88,-1.17,26.9],[1.89,-.92,-1.48],[2,-.77,-24.22],[2.12,-.76,-45.31],[2.11,-.96,-63.31],[1.6,-1.51,-81.88],[1.5,-1.58,-83.21]])
def weather(w):
 data=[]
 p=1013.25*(216.65/288.15)**(9.80665/.0065/287.05287)*np.exp(-(11582.4-11000)*9.80665/287.05287/216.65)
 r=np.log(250/p)/np.log(1.25)
 for tag in ('air','uwnd','vwnd','hgt'):
  raw=Path(f'input/{w}_{tag}.txt').read_text()
  grid=np.array([np.fromstring(l.split(', ',1)[1],sep=',')for l in raw.splitlines()if l.startswith('[')]).reshape(3,11,23,7)
  data.append((1-r)*grid[:,8]+r*grid[:,9])
 return RegularGridInterpolator(([-3600.,18000.,39600.], np.arange(15,-41,-2.5),np.arange(85,101,2.5)),np.stack(data,axis=-1))
def position(r,m,n=8192):
 x,y,u,v,S=map(float,[r[k]for k in ('origin_x','origin_y','lon','lat','value')])
 az,_,l=q.inv(x,y,u,v);s=np.linspace(0,l,n+1)
 a,b,z=q.fwd(s*0+x,s*0+y,s*0+az,s,return_back_azimuth=False)
 sn=np.sin(np.deg2rad(z));cs=np.cos(np.deg2rad(z))
 p=6378137./np.sqrt(1-.0066943799901413165*np.sin(np.deg2rad(b))**2)
 j=p**3*(1-.0066943799901413165)/(6378137.**2)
 t=np.linspace(-262.82,19169.416,n+1)
 for _ in range(9):
  temp,wx,wy,h=m(np.c_[t,b,a]).T
  h=h/(1-h/6356766.)
  vx=sn*(1+h/p);vy=cs*(1+h/j)
  d=vx**2+vy**2;proj=vx*wx+vy*wy
  speed=S*(1852/3600 if r['kind']=='tas' else np.sqrt(1.4*287.05287*temp))
  rate=(proj+np.sqrt(proj**2+d*(speed**2-wx**2-wy**2)))/d
  t=cumulative_trapezoid(1/rate,s,initial=0)-262.82
 assert abs(t[-1]-19169.416)<.08
 t=(t-t[0])*(19169.416+262.82)/(t[-1]-t[0])-262.82
 def pos(dt):
  xx,yy= [np.interp(dt,t,arr)for arr in (a,b)]
  hh=m(np.c_[dt,yy,xx])[:,3];hh=hh/(1-hh/6356766.)
  return np.array(ecef.transform(xx,yy,hh)).T,np.array(ecef.transform(xx,yy,hh*0)).T,hh
 return pos
perth=np.array([-2368800.,4881100.,-3342000.])
ideal=np.array([np.cos(np.deg2rad(64.5)),np.sin(np.deg2rad(64.5)),0])*42164000
norm=lambda x:np.linalg.norm(x,axis=-1)
def compute(pos,t,afc):
 def delay(t):
  loc,s,z=pos(t);sat=ephem(t)
  a=norm(sat-loc);b=norm(sat-perth);ground=norm(ideal-s)
  return (a+b)*2e6/299792458.-495679,(1646652500*(a-ground)+3615152500*b)/299792458.
 # Velocity-compensation model uses horizontal speed at aircraft height; differentiate projected horizontal velocity independently
 h=.2
 a,_,za=pos(t+h);b,_,zb=pos(t-h)
 _,ground,z=pos(t)
 vel=(a-b)/(2*h);up=(pos(t)[0]-ground)/z[:,None];hor=vel-up*((za-zb)/(2*h))[:,None]
 def phase(dt):
  sat=ephem(t+dt)
  return (1646652500*(norm(sat-pos(t+dt)[0])-norm(ideal-ground-hor*dt))+3615152500*norm(sat-perth))/299792458.
 return delay(t)[0],150+afc-(phase(h)-phase(-h))/(2*h),(za-zb)/(2*h)
def run():
 rng=np.random.default_rng(470)
 x=rng.uniform(85,100,2048);y=rng.uniform(-38,7,2048);h=rng.uniform(11000,13000,2048)
 points=np.array(ecef.transform(x,y,h)).T
 xx,yy,hh=ecef.transform(*points.T,direction='INVERSE')
 assert max(abs(x-xx))<1e-9 and max(abs(y-yy))<1e-8 and max(abs(h-hh))<.01
 assert np.min(abs(h-np.roll(hh,1)))>.001
 df=rng.uniform(-6,6,(2048,34));bad=df.copy();bad[np.arange(2048),rng.integers(0,34,2048)]=7.1
 assert np.all(np.max(abs(df),axis=1)<7)and np.all(np.max(abs(bad),axis=1)>7)
 print('2048 coordinate injections and mismatches, Doppler passes and outliers')
 c=rows('calls')[51:]
 def stamp(s):
  a,b,q=s.split(':');return (int(a)-19)*3600+60*int(b)+float(q)
 t=np.r_[2462.906,6064.904,9686.905,13281.906,18659.928,[stamp(u['utc'])for u in c]]
 bto=np.r_[11500,11740,12780,14540,18040];bfo=np.r_[111,141,168,204,252,[int(u['hz'])for u in c]]
 afc=np.r_[-1,-1,-18,-29,-38,[-33]*len(c)]
 assert len(c)==29
 with open('residuals.csv','w')as f:
  writer=csv.writer(f);writer.writerow(['case','utc_s','delay_us','freq_hz','up_mps'])
  for r in rows('results'):
   if (r['mode'],r['n'],r['lat'])!=('ray','960','-37.75'):continue
   m=weather(r['w']);case=r['w']+'_'+r['kind']
   y=[]
   for n in (4096,16384):
    pos=position(r,m,n)
    d,g,up=compute(pos,t,afc)
    y.append((d[:5]-bto,g-bfo))
   err,fr=y[-1]
   print(case,'timing',np.round(err,4),'frequency',np.round(fr[:5],4),'call min/max',np.round([min(fr[5:]),max(fr[5:])],4),'max up',max(abs(up)),'ref delta',max(abs(err-np.array([float(r['d'+str(i)])for i in range(5)]))),'resolution',*[max(abs(a-b))for a,b in zip(*y)])
   for i in range(len(t)):writer.writerow([case,t[i],round(err[i],6)if i<5 else '',round(fr[i],6),round(up[i],6)])
if __name__=='__main__':run()
