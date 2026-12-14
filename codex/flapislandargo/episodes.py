from run import *
from math import radians,sin,cos,hypot
from index import possible
def motion(x,y,a,b,s):
 az,_,m=G.inv(x,y,a,b)
 return [m,m*sin(radians(az))/s,m*cos(radians(az))/s]
def good(u,v):
 return all(x['code']=='703' and x['qc']==x['tqc']=='1' and x['accuracy']=='G' and x['within']=='1'for x in (u,v)) and u['file']==v['file'] and u['cycle']==v['cycle'] and u['utc']<v['utc']
def controls():
 rng=np.random.default_rng(483)
 for k in range(4000):
  x,y=centers[k%2]
  az=rng.uniform(-180,180);m=rng.uniform(1,99999)
  a,b,_=G.fwd(x,y,az,m)
  assert possible(b,b,a,a)
  t=rng.uniform(500,1000)
  d,u,v=motion(x,y,a,b,t)
  assert abs(d-m)<1e-5 and abs(u*t-m*sin(radians(az)))<1e-5 and abs(v*t-m*cos(radians(az)))<1e-5
  r=dict(code='703',qc='1',tqc='1',accuracy='G',within='1',file='a',cycle='1',utc='01')
  assert good(r,dict(r,utc='02'))
  z=dict(r,utc='02');z[rng.choice(list(r))]='0'
  assert not good(r,z)
 print('4000 motion and region injections, 4000 paired positive and negative controls')
controls()
rows=[r for r in csv.DictReader(open('hits.csv')) if r['within']=='1']
assert len(rows)==20 and not any(r['window']=='1' for r in rows)
assert {r['file']for r in rows}=={'1901793_Dtraj.nc','1901793_Rtraj.nc'}
out=[]
with Dataset('../raw/1901793_Dtraj.nc')as f:
 assert f['POSITIONING_SYSTEM'][:].tobytes().strip()==b'GPS'
 for c in sorted({int(r['cycle']) for r in rows}):
  d,e=([r for r in rows if r['cycle']==str(c)and '_'+mode+'traj' in r['file']]for mode in 'DR')
  assert good(*d)and good(*e)
  for a,b in zip(d,e):
   assert a['x']==b['x'] and a['y']==b['y'] and abs(day(a['utc'])-day(b['utc']))<6/86400
  t=[f['JULD_ADJUSTED'][int(a['i'])].item() for a in d]
  assert all(np.ma.is_masked(f['PRES'][int(a['i'])]) and f['JULD_ADJUSTED_QC'][int(a['i'])]==b'1' for a in d)
  assert f['CYCLE_NUMBER_INDEX'][c]==c and f['CYCLE_NUMBER_INDEX'][c+1]==c+1
  asc,first,start,end,last,desc=[f['JULD_'+name][c+int(name=='DESCENT_START')].item() for name in ['ASCENT_END','FIRST_LOCATION','TRANSMISSION_START','TRANSMISSION_END','LAST_LOCATION','DESCENT_START']]
  assert asc<first<start<end<last<desc and t==[first,last] and f['GROUNDED'][c]==b'N'
  x,y,a,b=[float(r[k])for r in d for k in ('x','y')]
  seconds=(last-first)*86400
  m,u,v=motion(x,y,a,b,seconds)
  assert abs(hypot((a-x)*111320*cos(radians(y)),(b-y)*110700)-m)<1
  out.append(dict(wmo=1901793,cycle=c,start=utc(first),end=utc(last),x0=x,y0=y,x1=a,y1=b,re0_km=d[0]['r'],re1_km=d[1]['r'],ma0_km=d[0]['m'],ma1_km=d[1]['m'],dt_s=round(seconds,2),net_m=round(m,2),east_ms=round(u,4),north_ms=round(v,4),asc=utc(asc),desc=utc(desc),park_dbar=round(float(f['REPRESENTATIVE_PARK_PRESSURE'][c]),2)))
 x,y=f['LONGITUDE'][:],f['LATITUDE'][:]
 i=np.flatnonzero(((f['MEASUREMENT_CODE'][:]==703)&(f['JULD'][:]>=ta)&(f['JULD'][:]<tb)).filled(False))
 r,m=distances(x[i].data,y[i].data)
 for j in np.flatnonzero(m<120):
  print('Mauritius sensitivity',f['CYCLE_NUMBER'][i[j]],utc(f['JULD'][i[j]]),r[j],m[j],G.inv(57.55,-20.35,x[i[j]],y[i[j]])[2]/1000)
save('episodes',out)
