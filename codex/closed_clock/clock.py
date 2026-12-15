import numpy as np,gsw,csv,pyproj
from pathlib import Path
from duct import channel
from controls import check
from scipy.interpolate import RegularGridInterpolator
def receiver():
 a=[(float(r[5]),float(r[4])) for x in open('stations.txt') if (r:=x.strip().split('|'))[1].startswith('H01W') and not r[-1]]
 assert len(a)==3
 return {'H01W':tuple(np.mean(a,axis=0)),'3376':(115+.824/60,-31-50.530/60)}
def points(src,dest,n):
 g=pyproj.Geod(ellps='WGS84')
 az,_,L=g.inv(*src,*dest)
 x,y,_=g.fwd(*[np.full(n,t,dtype=float) for t in (*src,az)],(np.arange(n)+.5)*L/n)
 return L,x,y
def get_profiles(F,tag,x,y):
 z=F['z00'].astype(float)
 val=[]
 for v in ('s','t'):
  field=F['A5B4'+v+'00'].copy()
  if tag!='annual':field[:len(F['z03'])]=F[tag+v+'03']
  vals=RegularGridInterpolator((F['lat'],F['lon']),field.transpose(1,2,0))(np.c_[y,x])
  val.append(vals)
 s,t=val
 p=gsw.p_from_z(-z,y[:,None]); sa=gsw.SA_from_SP(s,p,x[:,None],y[:,None])
 c=gsw.sound_speed_t_exact(sa,t,p)
 c2=gsw.sound_speed(sa,gsw.CT_from_t(sa,t,p),p)
 assert np.nanmax(abs(c2-c))<.15
 return z,c
def ray(z,c,d):
 missing=np.flatnonzero(~np.isfinite(c))
 k=missing[0] if len(missing) else len(c)
 if k<3:return None
 # Restrict the speed minimum to the upper 1500 m, and use deeper observations for the lower turn.
 i=np.argmin(c[:min(k,np.searchsorted(z,1500,side='right'))])
 if i==0 or i==k-1:return None
 # deeper anomalous extrema disallowed
 if np.argmin(c[:k])!=i:return None
 return channel(z[:k],c[:k],d)
def bounds(speed,km,n):
 assert 0<len(speed)<=n
 return tuple((np.sum(1/(speed+shift))+(n-len(speed))/cap)*1000*km/n for shift,cap in [(0,1600),(2,1600),(0,1430)])
def write(name,rows):
 with open(name,'w',newline='') as f:
  if not rows:return
  w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader()
  for row in rows:
   w.writerow({k:round(float(t),6) if isinstance(t,(np.floating,float)) else t for k,t in row.items()})
def run():
 check()
 # Regression for a truncated coastal profile and no complete path
 assert ray(np.array([0,500,1000]),np.array([1520,1500,1485.]),0)==None
 assert ray(np.array([0,500,1000]),np.full(3,np.nan),1)==None
 assert np.isclose(bounds(np.array([1500.]),3,2)[0],1+1500/1600)
 assert np.isclose(bounds(np.array([1500.,1500.]),3,2)[0],2)
 F=dict(np.load('fields.npz'));rows=[];pairs=[]
 refs={(r['site'],r['receiver']):float(r['km']) for r in csv.DictReader(open('geometry.csv'))}
 for r in csv.DictReader(open('sites.csv')):
  site=r['site']; orig=float(r['lon']),float(r['lat'])
  for tag,n in [('A5B4',80),('B5C2',80),('annual',80),('A5B4',160)]:
   times={}
   for recv,pos in receiver().items():
    L,x,y=points(orig,pos,n)
    assert abs(L/1000-refs[site,recv])<.00001
    z,C=get_profiles(F,tag,x,y)
    for delta in [0,1,3,5,10,15,20]:
     out=[ray(z,c,delta) for c in C]
     ix=np.array([i for i,q in enumerate(out) if q is not None],int)
     row=dict(site=site,era=tag,n=n,recv=recv,delta=delta,count=len(ix),km=L/1000)
     a=np.array([out[i] for i in ix]).reshape(-1,4)
     for k in ['shallowest','deepest','mean_cycle_km','speed','time_s','first_missing_km','filled_time_s','max_fill_km','fast_end_s','stress_s','slow_end_s']:row[k]=''
     if len(ix)>0:
      row.update(shallowest=a[:,1].min(),deepest=a[:,2].max(),mean_cycle_km=a[:,3].mean()/1000)
      row['fast_end_s'],row['stress_s'],row['slow_end_s']=bounds(a[:,0],L/1000,n)
      nearest=np.argmin(abs(np.arange(n)[:,None]-ix[None,:]),axis=1)
      fill=(1/a[nearest,0]).mean()*L
      row.update(filled_time_s=fill,max_fill_km=np.max(abs(np.arange(n)-ix[nearest]))*L/n/1000)
      if len(ix)==n:row.update(time_s=fill,speed=L/fill)
      else:row.update(first_missing_km=next(i+.5 for i,t in enumerate(out) if t is None)*L/n/1000)
     rows.append(row);times[recv,delta]=row
   for d in [0,1,3,5,10,15,20]:
    h=times['H01W',d];p=times['3376',d]
    if not h['filled_time_s']:continue
    L=h['km']*1000; event=2998; delay=float(r['delay_s'])
    available=event-1169.416-delay
    fill=h['filled_time_s']; speed=L/fill
    pairs.append(dict(site=site,era=tag,n=n,delta=d,complete=int(h['count']==n),required_mps=L/available,filled_mps=speed,filled_late_s=fill-available,filled_plus2_s=L/(speed+2)-available,filled_minus2_s=L/(speed-2)-available,emission_delay_fill_s=event-fill-1169.416,perth_fill_s=event+p['filled_time_s']-fill if p['filled_time_s'] else '',h01_missing_km=L/1000*(1-h['count']/n),late_fast_end_s=h['fast_end_s']-available,late_stress_s=h['stress_s']-available,late_slow_end_s=h['slow_end_s']-available))
 assert len(rows)==280
 write('profiles.csv',rows);write('timing.csv',pairs)
if __name__=='__main__':run()
