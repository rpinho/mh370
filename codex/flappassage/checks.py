"""Independent date-join, geometry and positive/negative regression checks."""
from study import *
def joins(meta,pos):
 # Randomly reorder, then shift nonzero to exclude all original pairs.
 rng=np.random.default_rng(29184)
 ss=pos[[v['stop']-1 for v in meta]]
 E=np.array([[v['end'],v['end_lon'],v['end_lat']] for v in meta])
 def count(a,b):
  mask=(abs(ss[a,0]-E[b,0])<=24)
  return np.count_nonzero(d_geo(ss[a[mask],1:],E[b[mask],1:])<=25)
 order=np.arange(len(ss));real=count(order,order)
 null=[]
 for i in range(5000):
  o=rng.permutation(order);null.append(count(o,np.roll(o,int(rng.integers(1,len(o))))))
 assert real>500 and max(null)<10
 print('joins',real,'shuffled mean, max',np.mean(null),max(null))
 return dict(check='date_and_position_join',n=len(ss),value=real,alternative_min=np.mean(null),alternative_max=max(null))
def reference(xy,a,b):
 # Independent per-fix azimuthal equidistant projection of original segments.
 # Preselect endpoints for efficiency, then solve nearest segment analytically.
 l=xy[0];m=xy[1];s=(abs(a[:,0]-l)<2)&(abs(a[:,1]-m)<2)
 def project(p):
  p=p[s];theta,_,rho=G.inv(np.full(len(p),l),np.full(len(p),m),p[:,0],p[:,1])
  t=np.deg2rad(theta);return (np.array([np.sin(t),np.cos(t)])*rho).T*.001
 A=project(a);D=project(b)-A
 t=np.clip(-(A*D).sum(axis=1)/np.maximum(1.e-18,(D*D).sum(axis=1)),0,1)
 return np.sqrt(((A+t[:,None]*D)**2).sum(axis=1).min())
def geometry(meta,pos):
 pts=np.vstack([pos[:,1:],np.array([[v['end_lon'],v['end_lat']] for v in meta])])
 rng=np.random.default_rng(4592847);out=[]
 for site,v in resolve().items():
  arr=[sh.get_coordinates(p)for p in sh.get_parts(v)]
  a=np.concatenate([x[:-1]for x in arr]);b=np.concatenate([x[1:]for x in arr])
  d=distance(pts,v);q=np.flatnonzero(d<110)
  sample=rng.choice(q,size=250,replace=False)
  marginal=np.flatnonzero((abs(d-50)<.23)|(abs(d-100)<.23)|((np.arange(len(d))>=len(pos))&(abs(d-25)<.23)))
  select=np.union1d(sample,marginal)
  chk=np.array([reference(pts[j],a,b)for j in select])
  err=d[select]-chk
  flips=sum(np.count_nonzero((d[select]<=c)!=(chk<=c))for c in (25,50,100))
  assert abs(err).max()<.23
  print('independent shore',site,len(select),err.min(),err.max(),'flips',flips)
  out.append(dict(check=site,n=len(select),value=flips,alternative_min=err.min(),alternative_max=err.max()))
 return out
def examples():
 R=list(csv.DictReader(open('primary_events.csv')))
 r={v['id']:v for v in R if v['site']=='Reunion100'}
 assert len(r)==87
 assert {k for k,v in r.items()if v['result']=='ground'}=={'32937','24746','57895','70854'}
 assert r['24746']['when']=='2004-07-24T06'
 e=r['300234063997720'];assert e['result']=='escape'and float(e['end_to_coast_km'])>180 and e['code']=='1'
 e=r['300234064826420'];assert e['result']=='escape'and e['returned']=='True'and e['terminal_local90']=='True'
 for item in R:
  if item['result']=='ground':
   assert item['code']=='1'and float(item['end_to_coast_km'])<=25
   assert -18<=hour(item['end_date']+':00:00Z')-hour(item['last_fix']+':00:00Z')<=24
  if item['result']=='escape':assert float(item['exit_km'])>2*radius(item['site'])
  assert float(item['days'])<=30 and float(item['entry_km'])<=radius(item['site'])
if __name__=='__main__':
 meta,pos=parse(); assert len(meta)==1164 and len(pos)==514452
 res=[joins(meta,pos)]+geometry(meta,pos)
 save('controls',res);examples()
