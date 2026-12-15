from acquire import *
import datetime as dt
from scipy.interpolate import RegularGridInterpolator as RGI
from pyproj import Geod
G=Geod(ellps='WGS84')
def km(p,q):
 a,b,c,d=np.broadcast_arrays(p[...,0],p[...,1],q[...,0],q[...,1])
 return np.array(G.inv(a.ravel(),b.ravel(),c.ravel(),d.ravel())[2]).reshape(a.shape)/1000
def save(n,r):
 with open(n+'.csv','w') as f:
  w=csv.DictWriter(f,r[0].keys(),lineterminator='\n');w.writeheader();w.writerows(r)
def readobs():
 obs=[];gd=rows('gdpwide')
 refs={(r['ID'],r['time']):r for r in rows('gdp')if r['ID']}
 for r in data:
  k=r['id'];records=[q for q in gd if q['ID']==k and q['time']>='2014-03-08']
  assert len(records)==61
  for i,q in enumerate(records):
   assert q['time']==(dt.datetime(2014,3,8)+dt.timedelta(hours=6*i)).isoformat()+'Z'
   assert q['drogue_lost_date']>'2014-03-23T00:00:00Z' and q['DrogueCenterDepth']=='15 m' and q['WMO']==r['wmo']
   if (k,q['time'])in refs:assert q==refs[k,q['time']]
  xy=np.array([[float(q['longitude']),float(q['latitude'])]for q in records])
  for i,tag in [(0,'start'),(-1,'end')]:assert xy[i].tolist()==[float(r[tag+'_'+k])for k in ['lon','lat']]
  obs.append(xy)
 assert len(set(r['wmo']for r in data))==14
 return np.array(obs)
def getbran():
 uv=[]
 for r in rows('upstream'):
  n=r['input'];p=Path('gdpwide.csv')if n=='gdp.csv'else Path(n)if n=='hycom_axes'else Path('../../drift_holdout')/n
  b=p.read_bytes()
  assert hashlib.sha256(b).hexdigest()==r['sha256']
  if n.endswith('dods'):
   h,s=b.split(b'Data:\n');assert ('Int16 '+n[5]+'[').encode()in h
   pieces=[]
   for m,dtype in [(17*2*351*401,'>i4'),(17,'>f8'),(2,'>f8'),(351,'>f8'),(401,'>f8')]:
    assert np.all(np.frombuffer(s,'>i4',2)==m)
    a=np.frombuffer(s,dtype,m,8);s=s[8+a.nbytes:];pieces.append(a)
   assert not s
   a,tm,dep,yy,xx=pieces
   assert np.array_equal(tm-12850,np.arange(17)-.5)
   assert np.max(abs(yy-np.linspace(-50,-15,351)))<.00001 and np.max(abs(xx-np.linspace(75,115,401)))<.00001
   assert np.allclose(dep,[12.5,17.515390396])
   a=a.reshape(17,2,351,401).astype(float);a[a==-32768]=np.nan
   f=(15-dep[0])/(dep[1]-dep[0]);uv.append(((1-f)*a[:,0]+f*a[:,1])*float(np.float32(.0003051851)))
 return ((tm-12850)*24,yy,xx),np.stack(uv,axis=-1)
def hy(r):
 j,i,N=tile(r)
 a=np.concatenate([decode((raw/(r['id']+f'_{k}.dods')).read_bytes(),m,N)for k,m in [(519,60),(579,61)]],axis=1)
 a=np.moveaxis(a,0,-1).astype(float);a[a==-32768]=np.nan
 return (t,y[j:j+N],x[i:i+N]),a*.001
def run(ax,v,p,u,steps,h,ref=False):
 p=np.array(p,dtype=float);u=np.broadcast_to(u,len(p)).copy().astype(float)
 if ref:ip=RGI(ax,v,bounds_error=False,fill_value=np.nan)
 def rate(t,z):
  q=np.column_stack([t,z[:,1],z[:,0]])
  if ref:flow=ip(q)
  else:
   ia=[];w=[]
   for j,a in enumerate(ax):
    k=np.searchsorted(a,q[:,j],side='right').clip(1,len(a)-1)-1
    ia.append(k);r=(q[:,j]-a[k])/(a[k+1]-a[k]);r[(r<0)|(r>1)]=np.nan;w.append(r[:,None])
   i,j,k=ia;c,b,a=w
   def layer(i):return (1-b)*((1-a)*v[i,j,k]+a*v[i,j,k+1])+b*((1-a)*v[i,j+1,k]+a*v[i,j+1,k+1])
   flow=(1-c)*layer(i)+c*layer(i+1)
  if ref:return flow
  lat=np.radians(z[:,1]);s=1-G.es*np.sin(lat)**2
  return np.rad2deg(flow*3600*np.column_stack([np.sqrt(s)/G.a/np.cos(lat),s**1.5/G.a/(1-G.es)]))
 def move(z,f,h):
  a=np.degrees(np.arctan2(f[:,0],f[:,1]))
  return np.column_stack(G.fwd(z[:,0],z[:,1],a,3600*h*np.hypot(*f.T))[:2])
 out=[]
 for _ in range(steps):
  a=rate(u,p)
  if ref:p=move(p,rate(u+h/2,move(p,a,h/2)),h)
  else:
   b=rate(u+h/2,p+h*a/2);c=rate(u+h/2,p+h*b/2);d=rate(u+h,p+h*c)
   p+=h*(a+2*b+2*c+d)/6
  u+=h
  if (_+1)*h in (6,24,72,240,360):out.append(p.copy())
 return np.stack(out)
def calculation(ax,v,o):
 # Every restart must use its observed fix.
 z=run(ax,v,o[:-1],np.arange(0,360,6),12,.5)
 a=run(ax,v,o[:1],0,720,.5)[:,0]
 b=run(ax,v,o[:1],0,2880,.125,True)[:,0]
 return km(a,o[[1,4,12,40,60]]),km(a,b)*1000,km(z[0],o[1:])
if __name__=='__main__':
 import sys
 obs=readobs();print(obs.shape)
 mode=sys.argv[1];assert mode in ['bran','hycom']
 if mode=='bran':B=getbran()
 else:
  for r in rows('tiles'):assert hashlib.sha256((raw/r['file']).read_bytes()).hexdigest()==r['sha256']
 out=[];reset=[]
 for r,o in zip(data,obs):
  k=r['id'];args=B if mode=='bran'else hy(r)
  errors,checks,six=calculation(*args,o)
  for i,(h,e,c)in enumerate(zip([6,24,72,240,360],errors,checks)):
   if mode=='bran' and h>=24:
    row,=[x for x in rows('predictions')if x['model']=='2023'and x['id']==k and x['scenario']=='matched'and int(x['hours'])==h]
    assert abs(float(row['error_km'])-e)<.00001,(row,e)
   if mode=='hycom'and r['group']=='previous' and h in (24,72,240):
    row,=[x for x in rows('earlier')if x['layer']=='drogue' and x['ID']==k and int(x['days'])*24==h]
    assert abs(float(row['error_km'])-e)<.001,(row,e)
   out.append(dict(id=k,group=r['group'],h=h,miss=round(e,6),check_m=round(c,5),stay=round(float(km(o[:1],o[h//6:h//6+1])[0]),6)))
  for j,s in enumerate(six):reset.append(dict(id=k,h=6*j,miss=round(s,6),stay=round(float(km(o[:-1],o[1:])[j]),6)))
  print(mode,k,errors,checks.max(),np.isfinite(six).sum(),flush=True)
 save(mode,out);save(mode+'6',reset)
