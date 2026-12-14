from native import *
from compare import dist,output
os.environ['FIELD_TABLE']='first.csv'
ids=['16539','16545','16550','101706','300234011279030']
origin={};obs0={};base={}
for r in read('fixes'):
 if r['id'] not in ids[:3]:continue
 x=[float(r['x']),float(r['y'])]
 if r['utc']=='2014-03-08T00:00:00Z':origin[r['id']]=x
 if r['utc']=='2014-03-23T00:00:00Z':obs0[r['id'],15]=x
for f,k in [('earlier','ID'),('pred','id')]:
 for r in read(f):
  if r['layer']!='surface' or int(r['days'])not in [1,3,10]:continue
  key=r[k],int(r['days'])
  if k=='ID':
   origin[r[k]]=[float(r['start_lon']),float(r['start_lat'])]
   assert r['obs_status']=='exact'
   obs0[key]=[float(r['obs_lon']),float(r['obs_lat'])]
   base[key]=[float(r['error_km']),float(r['stationary_km'])]
  else:
   obs0[key]=[float(r['ox']),float(r['oy'])]
   base[key]=[float(r['error']),float(r['stay'])]
for r in read('gdp15'):
 if r['ID']in ids and r['time']=='2014-03-23T00:00:00Z':obs0[r['ID'],15]=[float(r['longitude']),float(r['latitude'])]
assert len(base)==15 and len(origin)==5
points=np.array([origin[s]for s in ids])
basegrid,wind=load('ocean.npz')
rows=[]
for label,dx,ds in [('coarse',4,3),('daily',4,1),('spatial',1,3),('native',1,1)]:
 g=fields(Path('../validated'),1,dx,ds)
 for day in [1,3,10,15]:
  t=rk((g,wind),wind,0,points,0,day,1/64)
  q=integrate((g,wind),points,day,h=1/128)
  assert not t[:,3].any() and not q[:,3].any()
  for i,s in enumerate(ids):
   key=s,day
   if key not in obs0:continue
   z=obs0[key]
   d=float(dist(t[i,:2],z));stationary=float(dist(points[i],z))
   if key in base:assert abs(stationary-base[key][1])<.00006
   rows.append(dict(grid=label,days=day,buoy=s,BRAN=round(d,5),HYCOM=base.get(key,[''])[0],stationary=round(stationary,5),check_m=round(float(dist(t[i,:2],q[i,:2]))*1000,5)))
output('matched',rows)
