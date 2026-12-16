from lens import *
from pyproj import Geod
from scipy.optimize import minimize_scalar
sphere=Geod(a=R,b=R)
def exact(o,r,p,s,j):
 # Resolve the two boundary arcs independently by spherical cosines and evaluate each on a continuous bearing axis.
 vals=[]
 for a,r1,b,r2 in [(o,r,p,s),(p,s,o,r)]:
  mid,_,D=sphere.inv(*a[::-1],*b[::-1])
  if D>r1+r2:return np.nan
  if D+r2<r1:continue
  u,v,w=np.array([D,r1,r2])/R
  half=np.degrees(np.arccos(np.clip((np.cos(w)-np.cos(u)*np.cos(v))/(np.sin(u)*np.sin(v)),-1,1)))
  def f(x):
   lon,lat,_=sphere.fwd(*a[::-1],x,r1)
   return early.obs[j]-predict_bto_us(times[j],lat,lon,35000.)
  edges=np.linspace(mid-half,mid+half,9)
  vals.extend(map(f,edges))
  for l,h in zip(edges,edges[1:]):vals.append(minimize_scalar(f,bounds=(l,h),method='bounded').fun)
 return min(vals)
def earliest(o,m,shift=0):
 # Outgoing lower error bound at R600. Height is fixed before the descent.
 span=early.clock[0]-shift
 # Expand the time range on the early side when testing an early departure.
 a=min(start,start+shift)
 c=math.degrees(400*span/R)
 xs=c/math.cos(math.radians(abs(o[0])+c))
 box=itertools.product([a,times[0]],breakpoints(o[0]-c,o[0]+c,atm.lat),breakpoints(o[1]-xs,o[1]+xs,atm.lon))
 u,v,T=np.array([atm.sample(t,350,y,x)[:3]for t,y,x in box]).T
 gs=m*math.sqrt(GAMMA_AIR*R_AIR*max(T))+max(np.hypot(u,v))
 assert gs<400
 r=gs*span+1
 n=16384
 y,x=circle(*o,r,n)
 pred=(early.length(early.S[0]-early.xyz(x,y,35000*.3048))+early.S0[0])*2e6/early.C-495679
 lower=min(pred)-early.obs[0]-1.02*math.pi*r/n*2e6/early.C
 test=minimize_scalar(lambda az: predict_bto_us(times[0],*sphere.fwd(*o[::-1],az,r)[:2][::-1],35000)-early.obs[0],bounds=(180,360),method='bounded').fun
 assert 0<test-lower<.08
 return lower
def verify():
 allbounds=list(csv.DictReader(open('lens.csv')))
 results=[]
 for rec in allbounds:
  key=rec['branch']
  d=tracks[key]
  group=rec['scenario']
  if key==tag:
   shift=next(float(q['entry_delay'])for q in controls if ('continuous' if float(q['km'])==0 else q['km']+'_'+q['angle'])==group)
  else:shift=0.
  j=next(i for i,q in enumerate(measure) if q['clock']==rec['utc'])
  t,p=prehold(d,shift)
  o=starts[rec['source']]
  r,s=float(rec['r1']),float(rec['r2'])
  d0=float(rec['needed_us'])
  d1=exact(o,r,p,s,j)
  assert 0<=d1-d0<1
  i=earliest(o,float(rec['speed_in']))
  results.append(dict(**rec,analytic_us=d1,R600_lower_us=i,db_max_600=63-i,db_min_1200=d0-29,conflict_margin_us=i+d0-92))
 save('clock_checks',results)
 for q in results:
  if q['branch']==tag and q['speed_out']=='0.84' and q['utc']==measure[5]['clock']and q['scenario']=='continuous':print(q['source'],*[round(q[a],3) for a in ['analytic_us','R600_lower_us','db_max_600','db_min_1200','conflict_margin_us']])
 print('total',len(results),'enclosure slack',max(q['analytic_us']-float(q['needed_us'])for q in results))
 # The actual unmodified incoming trajectory lies in both discs at both observation times.
 for k,d in tracks.items():
  t,p=prehold(d,float(controls[0]['entry_delay']) if k==tag else 0)
  positions,bt,*_=score(d['pre_track_deg'],starts['published'])
  for j in (5,7):
   q=next(q for q in results if q['branch']==k and q['source']=='published' and q['speed_out']=='0.84' and q['utc']==measure[j]['clock'])
   assert spherical(starts['published'],*positions[j])<float(q['r1'])
   assert spherical(p,*positions[j])<float(q['r2'])
   assert bt[j]<=-q['analytic_us'] and bt[0]>=q['R600_lower_us']
 assert len(results)==146
if __name__=='__main__':verify()
