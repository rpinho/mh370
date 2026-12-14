from data import *
from datetime import date
from collections import defaultdict
from itertools import chain
N=(date(2015,7,29)-date(2014,3,8)).days*4
assert N==2032
def geo(x,y):
 ellip=g.inv(x,y,np.full(len(x),55.5),np.full(len(y),-21.1))[2]/1000
 a,b=np.radians(x-55.5),np.radians(y)
 c=np.radians(-21.1)
 sph=12742*np.arcsin(np.sqrt(np.sin((b-c)/2)**2+np.cos(b)*np.cos(c)*np.sin(a/2)**2))
 return ellip,sph
def summarize(d):
 win=d[:N+1];assert len(win)>0
 hit=np.flatnonzero(win<=300)
 return len(win)==N+1 and np.isfinite(win).all(),round(float(np.min(win)),3),int(np.argmin(win))/4,hit[0]/4 if hit.size else '',int(bool(hit.size)),int(bool(np.min(win)<=100))
rng=np.random.default_rng(13995)
r=rng.uniform(5,95,4096)
x,y,_=g.fwd(np.full(len(r),55.5),np.full(len(r),-21.1),rng.uniform(0,360,len(r)),r*1000)
e,s=geo(x,y)
assert np.max(abs(r-e))<1e-7 and (abs(s/e-1)<.006).all()
for j,(offset,dst) in enumerate(zip(rng.integers(0,N+1,len(r)),e)):
 z=np.full(N+2,1700.0)
 z[offset]=dst
 assert summarize(z)==(True,round(float(r[j]),3),offset/4,offset/4,1,1)
 z[offset]=1700;z[-1]=dst
 assert summarize(z)==(True,1700.,0.,'',0,0)
 assert summarize(z[:offset+1])[0]==(offset==N)
assert summarize(np.array([300.,100.]))==(False,100.,.25,0.,1,1)
assert summarize(np.array([300.1]))==(False,300.1,0.,'',0,0)
assert (abs(rng.permutation(e)-r)<1e-7).sum()<10
print('4096 hits, controls, cutoffs passed')
data=defaultdict(list)
for q in chain(tracks(),*(rows(lzma.decompress(p.read_bytes()))for p in sorted(Path('.').glob('new*.csv.xz')))):
 data[q[0]].append(q)
assert set(data)==ids
def fill(t,d):
 u=(t-t[0]).astype('timedelta64[h]').astype(int)
 assert np.all(u%6==0) and np.all(np.diff(u)>0)
 idx=u//6
 vals=np.full(idx[-1]+1,np.inf)
 vals[idx]=d
 return idx,vals
t_test=np.datetime64("2000-01-01T00","h")+np.array([0,6,18,12200+4])
idx,v=fill(t_test,[800.,700.,250.,10.])
assert summarize(v)==(False,250.,.75,.75,1,0)
lookup={};scores={};ticks={};gapped=0
for i,a in data.items():
 a.sort(key=lambda q:q[1])
 t=np.array([q[1][:-1]for q in a],dtype='datetime64[h]')
 if not (np.diff(t)==np.timedelta64(6,'h')).all(): gapped+=1
 lookup[i]={q[1]:j for j,q in enumerate(a)}
 scores[i]=geo(np.array([float(q[3])for q in a]),np.array([float(q[2])for q in a]))
 ticks[i],egrid=fill(t,scores[i][0])
 scores[i]=egrid,fill(t,scores[i][1])[1]
print('gapped IDs',gapped)
assert gapped==14
for q in wide:
 i,t=q[:2]
 if i in ids:assert data[i][lookup[i][t]]==q
print('tracks',len(data),'fixes',sum(map(len,data.values())))
def write(name,rows):
 with open(name+'.csv','w',newline='')as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def pooled(rad,mode=None):
 d={}
 for ((_,m),r),group in points.items():
  if r==rad and (mode is None or mode==m):
   for i,q in group.items():
    if i not in d or q[1]<d[i][1]: d[i]=q
 return d
stats=[];entries=[];diff=0;hits=set()
for rad in [50,25]:
 for k,group in [('all',pooled(rad))]+[(('pooled',m),pooled(rad,m))for m in sorted({u[1] for u,r in points})]+[(u,z)for (u,r),z in points.items()if r==rad]:
  cases=[]
  for i,q in sorted(group.items()):
   t=q[1];j=ticks[i][lookup[i][t]]
   a,b=(summarize(d[j:])for d in scores[i])
   diff+=a[4:]!=b[4:]
   full,km,dt,arrival,hit,inner=a
   if hit:hits.add(i)
   off=bool(q[4] and not q[4].startswith('1970') and q[4]<=t)
   flag=2<=int(t[5:7])<=4 and off
   cases.append(dict(id=i,time=t,lat=q[2],lon=q[3],season_off=int(flag),full=int(full),last_day=np.flatnonzero(np.isfinite(scores[i][0][j:j+N+1]))[-1]/4,min_km=km,min_day=dt,arrival=arrival,hit=hit,inner=inner))
  if k=='all':entries.extend(dict(radius=rad,**c)for c in cases)
  for season in [0,1]:
   sl=[c for c in cases if not season or c['season_off']]
   stats.append(dict(radius=rad,i='pooled' if k=='all' else k[0],mode='all' if k=='all' else k[1],season_off=season,n=len(sl),full=sum(c['full']for c in sl),hit=sum(c['hit']for c in sl),inner=sum(c['inner']for c in sl),uncertain=sum(not c['full']and not c['hit']for c in sl),min_km=min((c['min_km']for c in sl),default='')))
write('cohort',entries)
write('groups',stats)
print('sphere hit differences',diff)
for c in stats:
 if c['i']=='pooled':print(*c.values())
for c in entries:
 if c['hit']:print(*c.values())
assert hits=={'132634','300234066023030'}
assert diff==0 and not any(c['inner']for c in stats)
assert [(c['n'],c['full'],c['hit'],c['uncertain']) for c in stats if c['mode']=='all']==[(115,49,1,65),(15,4,0,11),(85,33,2,51),(15,4,0,11)]
