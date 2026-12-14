# Check serialized lines independently via ECEF tangent plane and queue fill.
import csv,math,json,zlib,hashlib
import numpy as np,shapely as sh
from collections import defaultdict
from pyproj import Transformer,Geod
from pathlib import Path
from math import sin,cos,sqrt,pi
g=Geod(ellps='WGS84')
assert __debug__
centers=[x['centroid_deg'] for x in json.loads(Path('summary.txt').read_text().split('\n',2)[2])]
ecef=Transformer.from_crs(4979,4978,always_xy=True)
def xy(k,x,y):
 lon,lat=centers[k];a,b=np.radians([lon,lat])
 u=np.array([[-sin(a),cos(a),0],[-cos(a)*sin(b),-sin(a)*sin(b),cos(b)]])
 xyz=np.array(ecef.transform(x,y,np.zeros_like(x)))
 return (xyz.T-np.array(ecef.transform(lon,lat,0)))@u.T
def shape(k):
 f=json.loads(Path('gp.json').read_text());data=Path('gp.blocks').read_bytes()
 a,_,x,_,e,y=f['trans'];lon,lat=centers[k]
 p=int((lat-y)/e);q=int((lon-x)/a)
 cache={}
 def zero(i,j):
  key=f'{i//512},{j//512}'
  if key not in cache:
   b,n,h,_=f['blocks'][key]
   cache[key]=np.frombuffer(zlib.decompress(data[b:b+n]),'<u2').reshape(512,512)
  return cache[key][i%512,j%512]==0
 seed=min(((i,j)for i in range(p-10,p+11)for j in range(q-10,q+11) if zero(i,j)),key=lambda ij:(ij[0]-p)**2+(ij[1]-q)**2)
 seen=set();todo=[seed]
 while todo:
  i,j=todo.pop()
  if (i,j) in seen or not zero(i,j):continue
  seen.add((i,j));todo.extend([(i+1,j),(i-1,j),(i,j+1),(i,j-1)])
  assert len(seen)<6000
 i,j=np.array(sorted(seen)).T
 pts=np.vstack([xy(k,x+(j+dx)*a,y+(i+dy)*e) for dx,dy in [(0,0),(0,1),(1,0),(1,1),(.5,.5)]])
 return pts,sh.convex_hull(sh.multipoints(pts))
def rect(a,b,side,outer):
 delta=b-a;u=delta/np.linalg.norm(delta)
 v=np.array([-u[1],u[0]])*side
 return sh.Polygon([a+v*40,b+v*40,b+v*outer,a+v*outer])
def verify():
 patches=[shape(k) for k in range(10)]
 assert sum(len(x)for x,p in patches)==30378*5
 rows=defaultdict(list)
 for line in csv.DictReader(open('lines.csv')):
  values=list(map(float,line.values()));outer,pad,k,view,j=map(int,values[:5])
  A,B=xy(k,*np.array(values[5:9]).reshape(2,2).T)
  rows[outer,pad,k,view].append((A,B))
 worst=1e6;lost=0;tested=0
 for (outer,pad,k,view),ls in rows.items():
  polys=[rect(a,b,1,outer)for a,b in ls]
  pts,hull=patches[k];total=sh.union_all(polys)
  # Dynamic range is < 1 km, allow 0.1 mm projection discrepancy
  assert sh.covers(sh.buffer(total,1e-4),sh.buffer(hull,pad,quad_segs=128)),(outer,pad,k,view)
  assert np.all(sh.contains_xy(sh.buffer(total,1e-4),*pts.T))
  worst=min(worst,sh.distance(total.boundary,hull)-pad)
  for j in range(len(polys)):
   missing=sh.union_all(polys[:j]+polys[j+1:])
   missed=not sh.covers(sh.buffer(missing,.0001),sh.buffer(hull,pad))
   lost+=int(missed);tested+=1
 print('full strip groups',len(rows),'minimum buffer excess m',round(worst,4),'detected dropped lines',lost,'of',tested)
 assert len(rows)==240 and lost==tested
 return rows
def direction(theta):return np.array([cos(theta),sin(theta)])
def arc(p,h,r,t):
 # Mid-bearing chord identity, independent of the solver's centers
 return p+2*r*sin(abs(t)/2)*direction(h+t/2),h+t
def check_link(p,h,r,t,d,u,a,goal):
 q,v=arc(p,h,r,t)
 end,w=arc(q+d*direction(v),v,r,u)
 return max(np.linalg.norm(end-a),np.linalg.norm(direction(w)-direction(goal)))
def routes(rows):
 js=Path('phase3.js').read_text()
 tr=next(iter(json.loads(js[js.index('{'):js.rindex('}')+1])['data'].values()))
 loc={s:(lon,lat)for s,lat,lon,*_ in tr}
 order=[9,8,7,6,5,4,0,1,2,3]
 locs=[loc['2026-01-20 19:00Z'],*[centers[k]for k in order],loc['2026-01-23 12:00Z']]
 bearings=[g.inv(*p,*q)for p,q in zip(locs,locs[1:])]
 speed=3.665*1852
 trans=sum(x[2] for x in bearings)/speed
 assert abs(trans*3.665-129.5856)<.0001
 pths=defaultdict(list)
 for rec in csv.DictReader(open('paths.csv')):
  pths[tuple(int(rec[k]) for k in ['views','r','site'])].append(list(map(float,list(rec.values())[6:])))
 total=defaultdict(float);worst=0
 for (looks,r,k),ls in pths.items():
  i=order.index(k)
  starts=direction(math.radians(-90-bearings[i][1]))
  ends=direction(math.radians(90-bearings[i+1][0]))
  lines=rows[160,50,k,0]+(rows[160,50,k,1]if looks==2 else [])
  assert len(ls)==len(lines)+1
  prior=np.zeros(2)
  for j,(idx,x,y,h,t,d,u,ax,ay,goal,bx,by)in enumerate(ls):
   A=np.array([ax,ay]);B=np.array([bx,by]);P=np.array([x,y])
   assert idx==j and d>=0 and np.linalg.norm(prior-P)<1e-6 and np.linalg.norm(starts-direction(h))<1e-7
   worst=max(worst,check_link(P,h,r,t,d,u,A,goal))
   if j<len(lines):
    a,b=lines[j]
    assert min(np.linalg.norm(a-A)+np.linalg.norm(b-B),np.linalg.norm(b-A)+np.linalg.norm(a-B))<.0001
    assert np.linalg.norm((B-A)/np.linalg.norm(B-A)-direction(goal))<1e-6
   else:assert np.linalg.norm(A)+np.linalg.norm(B)+np.linalg.norm(direction(goal)-ends)<1e-7
   total[looks,r]+=np.linalg.norm(B-A)+r*(abs(t)+abs(u))+d
   starts=direction(goal);prior=B
 assert worst<1e-6 and len(total)==8
 print('linked path families',len(total),'maximum defect below 1 micrometre')
 checks=0
 for rec in csv.DictReader(open('results.csv')):
  if rec['mode']=='linked' and rec['outer']=='160' and rec['buffer']=='50':
   z=total[int(rec['views']),int(rec['r'])]
   assert abs(z/1000-float(rec['km']))<.00001
   remaining=62-trans-z/5556-int(rec['count'])*int(rec['extra_min_per_line'])/60
   assert abs(remaining-float(rec['margin_h']))<.00001
   checks+=1
 assert checks==24
def injections():
 from arcs import tangent
 rng=np.random.default_rng(54123)
 for x,y,h,q,w,k,r in rng.uniform(-1,1,(4096,7)):
  p=complex(x,y)*350;end=complex(q,w)*350;R=25+175*abs(r)
  cost,t,d,u=tangent(p,h*pi,end,k*pi,R)
  args=(np.array([p.real,p.imag]),h*pi,R,t,d,u)
  v=np.array([end.real,end.imag])
  assert check_link(*args,v,k*pi)<1e-6
  assert check_link(*args,v+direction(20*h),k*pi)>.999
 # randomized artificial swath samples and out-of-range controls
 for _ in range(4096):
  a=rng.uniform(-500,500,2);h=rng.uniform(-pi,pi)
  along=direction(h);cross=direction(h+pi/2)
  b=a+500*along;poly=rect(a,b,1,160)
  c=a+rng.uniform(.1,499.9)*along
  assert sh.contains_xy(poly,*(c+rng.uniform(40.1,159.9)*cross))
  assert not sh.contains_xy(poly,*(c+rng.uniform(-100,39.9)*cross))
 print('4096 links, 4096 endpoint errors, 4096 valid strips and 4096 blind-side controls checked')
if __name__=='__main__':
 routes(verify());injections()
