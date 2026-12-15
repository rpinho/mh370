from inner import *
from collections import defaultdict
L=e.L
def test(late,early):
 r={int(t['i']):t for t in late}
 seen=set();gaps=[];dx=[];alt=[];freq=[];flips=0
 accepted=defaultdict(list)
 for u in early:
  i=int(u['i']);y=r[i]
  k=i,u['model'],int(u['smooth'])
  assert k not in seen
  seen.add(k)
  f=lambda a:float(u[a])
  p=f('inbound'),f('outbound'),f('exit_track'),f('begin'),k[2]
  t=np.r_[-1914.096,-1905.096,L.call,m.w.t0]
  assert t[0]<L.start<t[1]
  x,z=L.walk(np.r_[L.start,t[1:]],p,e.h,n=1301)
  assert abs(x[0]-L.x0)+abs(z[0]-L.y0)<1e-10
  # Backward to first reading, in local WGS84 radii of curvature at altitude
  radius=6378137/(1-m.w.e.e2*np.sin(L.y0*L.rad)**2)**.5
  s=p[0]*L.K*(t[0]-L.start)
  x[0]+=s*np.sin(296*L.rad)/(radius+e.h)/np.cos(L.y0*L.rad)/L.rad
  z[0]+=s*np.cos(296*L.rad)/((1-m.w.e.e2)*radius**3/6378137**2+e.h)/L.rad
  assert x[0]>L.x0 and z[0]<L.y0
  d=L.g.inv(x[-1],z[-1],float(y['x']),float(y['y']))[-1];gaps.append(d)
  dx.append(f('gap_m'))
  v,a=L.velocity(t,p);H=np.full_like(t,e.h)
  delays=L.timing(t[:2],x[:2],z[:2],H[:2])-[12500,12480]
  df=L.dop(t,x,z,H,v,a,np.r_[9,9,L.call*0+8,0])[:-1]-np.r_[144,143,L.fobs]
  freq.append(max(abs(df[2]-f('call')),abs(max(abs(df[2:]))-f('allcall'))))
  speed=390<=min(p[:2]) and max(p[:2])<=540 and abs(296-p[2])*(1+.5*k[2])/L.dt<1.5
  assert speed==bool(f('speed'))
  q=speed and max(abs(delays))<=29 and max(abs(df[:3]))<=7
  assert q==bool(f('pass1')),(u,delays,df[0:3],d)
  assert (q and max(abs(df[2:]))<=7)==(q and f('allcall')<=7)
  accepted[i].append((speed,q,q and f('allcall')<=7))
 print('max gap',max(dx),'midpoint',max(gaps),'freq',max(freq))
 assert max(dx)<1 and max(gaps)<.04 and max(freq)<.005
 assert set(accepted)=={i for i,t in r.items()if max(float(t[c+'_480_max_delay'])for c in e.cols)<=58}
 assert all(len(z)==8 for z in accepted.values())
 return {i:[i in accepted,*((np.all(accepted[i],axis=0))if i in accepted else [False]*3)]for i in r}
if __name__=='__main__':
 read=m.w.e.read
 late=read('late.csv');early=read('early.csv')
 assert len(late)==2051
 for u,row in zip(late,samples(),strict=True):
  assert max(abs(float(u[k])-x)for k,x in zip(('i','x','y','angle','r'),row))<1e-6
 assert max(abs(float(v)-float(late[0][k]))for k,v in read(base/'displaced'/'displaced.csv')[0].items())<1.e-8
 sels=test(late,early)
 outer=test(read(base/'displaced'/'displaced.csv'),read(base/'lightcall'/'early.csv'))
 assert np.array_equal(np.sum(list(outer.values())[1:],axis=0)[[0,2,3]],[126,14,6])
 assert np.array_equal(outer[0],sels[0])
 flip=[]
 for u in late:
  i=int(u['i'])
  if (max(float(u[c+'_120_max_delay'])for c in e.cols)<=58)!=sels[i][0]:flip.append(i)
 print('120-480 flips',flip)
 for i in (0,-1,-2):
  print('special',i,sels[i],max(float(late[i if i==0 else -3-i][c+'_480_max_delay'])for c in e.cols))
 rows=[]
 for u in late[1:2049]:
  i=int(u['i'])
  rows.append(dict(i=i,km=float(u['r'])/1000,**dict(zip(('later','speed','early','full'),map(int,sels[i])))))
 for i in range(0,10,2):
  group=[list(u.values())[2:]for u in rows if i<=u['km']<i+2]
  print(i,len(group),np.sum(group,axis=0))
 print('total',np.sum([list(u.values())[2:]for u in rows],axis=0))
 m.w.e.write('screen',rows)
 assert not flip
 assert all(sels[0]) and not sels[-1][0] and not sels[-2][0]
 assert [sum(a[k]for a in rows)for k in ('later','speed','early','full')]==[1014,1014,1014,1013]
 assert max(float(u['gap_m'])for u in early)<.03
