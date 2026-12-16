"""Relax to entire spherical discs reachable from both anchors. Upper-bound the timing over their intersection."""
from envelope import *
import functools
@functools.lru_cache(None)
def incoming(origin,duration,speed):
 # Bounding rectangle covers every track at 400 m/s since the initial fix.
 u=math.degrees(400*duration/R);l=u/math.cos(math.radians(abs(origin[0])+u))
 lat=breakpoints(origin[0]-u,origin[0]+u,atm.lat)
 lon=breakpoints(origin[1]-l,origin[1]+l,atm.lon)
 assert atm.lat[0]<lat[0] and lat[-1]<atm.lat[-1] and atm.lon[0]<lon[0] and lon[-1]<atm.lon[-1]
 assert atm.t_sec[1]<start<start+duration<atm.t_sec[2]
 values=np.array([atm.sample(t,350,y,x)[:3]for t,y,x in itertools.product((start,start+duration),lat,lon)])
 gs=math.sqrt(GAMMA_AIR*R_AIR*max(values[:,2]))*speed+max(np.hypot(values[:,0],values[:,1]))
 assert gs<400
 return duration*gs+1
def circle(y,x,r,n):
 a,b=np.radians([y,x])
 psi=np.arange(n)*2*math.pi/n
 lat=np.arcsin(np.sin(a)*np.cos(r/R)+np.cos(a)*np.sin(r/R)*np.cos(psi))
 lon=b+np.arctan2(np.sin(psi)*np.sin(r/R)*np.cos(a),np.cos(r/R)-np.sin(a)*np.sin(lat))
 return np.degrees(lat),np.degrees(lon)
def spherical(p,y,x):
 h=np.sin(np.radians(y-p[0])*.5)**2+np.cos(np.radians(y))*np.cos(np.radians(p[0]))*np.sin(np.radians(x-p[1])*.5)**2
 return 2*R*np.arcsin(np.sqrt(h))
def bound(o,r,p,s,j,n=8192):
 if spherical(o,*p)>r+s:return np.nan
 vals=[]
 for a,r1,b,r2 in [(o,r,p,s),(p,s,o,r)]:
  y,x=circle(*a,r1,n)
  assert np.max(abs(spherical(a,y,x)-r1))<1e-5 and x.min()>70 and x.max()<120
  margin=math.pi*r1/n+.0001
  ok=spherical(b,y,x)<=r2+margin
  if not ok.any():continue
  xyz=early.xyz(x[ok],y[ok],35000*.3048)
  assert np.degrees(np.arctan2(early.S[j,1],early.S[j,0]))<x.min()
  hi=(early.length(early.S[j]-xyz).max()+early.S0[j]+1.02*margin)*2e6/early.C-495679
  vals.append(hi)
 assert vals
 return early.obs[j]-max(vals)
def rows(k,d,t,p,origin,scenario,speed,j,style='current'):
 o=starts[origin]
 m=speed if style=='boost' else .84
 r=incoming(o,early.clock[j],m)
 s=upper(d,p,t,times[j],10,speed)+1
 z=bound(o,r,p,s,j)
 return dict(branch=k,source=origin,scenario=scenario,mode=style,utc=measure[j]['clock'],speed_in=m,speed_out=speed,r1=r,r2=s,km_slack=(r+s-spherical(o,*p))/1000,needed_us=z)
if __name__=='__main__':
 records=[]
 for k,d in tracks.items():
  shift=float(controls[0]['entry_delay']) if k==tag else 0
  t,p=prehold(d,shift)
  for j in [5,7]:
   for name in starts if k==tag else ['published']:
    for speed in ([.84,.86,.87,.88,.89,.9] if k==tag else [.84]):
     for style in (['current','boost'] if speed>.84 else ['current']):
      q=rows(k,d,t,p,name,'continuous',speed,j,style)
      records.append(q)
      if k==tag and name=='published':
       print(j,style,speed,round(q['needed_us'],2),round(q['km_slack'],2))
  if k==tag:
   for a in controls[1:]:
    t,p=prehold(d,float(a['entry_delay']))
    for j in [5,7]:
     records.append(rows(k,d,t,p,'published',a['km']+'_'+a['angle'],.84,j))
 save('lens',records)
 for j in (5,7):
  z=[q['needed_us']for q in records if q['branch']==tag and q['source']=='published'and q['speed_out']==.84 and q['utc']==measure[j]['clock']]
  print(len(z),min(z),max(z))
