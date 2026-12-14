from pathlib import Path
import os,sys,numpy as np
root=Path(os.environ['MH_ROOT'])
sys.path.insert(0,str(root/'fuelanchor'))
import calibrate as z
from calibrate import a,s,e,f
from runpf import w,C,model,mainleg
from scipy.integrate import cumulative_trapezoid as cum
from scipy.interpolate import CubicSpline
from contextlib import chdir
cal=z.early('smooth')[0]['Boeing']
G,K=e.G,e.K
def press(H):return 1013.25*(f.standard(H)/288.15)**(G/.0065/f.R)*np.exp(-np.maximum(H-11000,0)*G/(216.65*f.R))
h0=380*30.48;floor=290*30.48
def alt(t,rate):
 u=np.minimum(t/12,1)
 dist=rate*(12*(u**3-.5*u**4)+np.maximum(t-12,0.))
 left=h0-dist-floor
 return floor+np.where(left>=300,left,300*np.exp(np.minimum(0,(left-300)/300)))
def fields(x,y,t,H,wx):
 fn,lev=C.a.field(wx)
 raw=fn(np.column_stack([t,y,x]));P=press(H)
 j=np.searchsorted(-lev,-P)-1; ii=np.arange(len(j))
 b=np.log(lev[j]/P)/np.log(lev[j]/lev[j+1])
 T,E,N,Z=(raw[ii,j]*(1-b[:,None])+raw[ii,j+1]*b[:,None]).T
 return T,E,N,C.R*Z/(C.R-Z),P
def grad(q,t):return np.gradient(q,t,edge_order=2)
def track(r,main,sec,rate,slow,step,brake):
 t=np.linspace(f.end-sec,f.end,int(sec/step)+1)
 x,y,U,N=[np.interp(t,main[0],v)for v in main[1:]]
 H=alt(t-t[0],rate)
 T,u,n,h,P=fields(x,y,t,H,r['w'])
 if slow:
  v0=np.hypot(U[0]-u[0],N[0]-n[0])
  ratio=np.maximum(0,v0-420*K)/np.hypot(U,N)
  p=np.minimum((t-t[0])/180,1)
  fac=1-ratio*p*p*(3-2*p)
  U=U*fac;N=N*fac
 if brake:
  rsec=t-t[0]
  q=np.clip((rsec-6)/6,0,1)
  drop=.7*(np.minimum(6,rsec)+6*(q-q**3+.5*q**4))
  mult=1-drop/np.hypot(U,N)
  U=U*mult;N=N*mult
 for j in range(2):
  mid=lambda v:(v[:-1]+v[1:])*.5
  X,Y=e.move(x[0],y[0],mid(U)*step,mid(N)*step,mid(h))
  x=np.r_[x[0],X]; y=np.r_[y[0],Y]
  T,u,n,h,P=fields(x,y,t,H,r['w'])
 up=grad(h,t)
 V=np.sqrt((U-u)**2+(N-n)**2+up**2)
 acc=np.array([grad(U,t),grad(N,t),G+grad(up,t)])/G
 A=np.sum(acc*np.array([U-u,N-n,up]),axis=0)/V
 n2=np.sum(acc**2,axis=0)-A**2
 qS=.5*V**2*P*100/(f.R*T)*427.8
 path=(t,h,P,T,V,A,n2,qS)
 if t[0]>e.finish:
  m=e.finish+np.array([-1,0,1])
  xx,yy,uu,nn=[np.interp(m,main[0],v)for v in main[1:]]
  hh=fields(xx,yy,m,m*0+h0,r['w'])[3]
  state=xx[1],yy[1],hh[1],uu[1],nn[1],(hh[2]-hh[0])/2
 else:state=tuple(np.interp(e.finish,t,v) for v in [x,y,h,U,N,up])
 return path,state
def prep(step,brake=0):
 for r in e.read(root/'pressureheight/results.csv'):
  if not (r['mode']=='ray' and r['lat']=='-37.75' and r['n']=='960'):continue
  main=mainleg(r,2.)
  m=r['w']+'_'+r['kind']
  for sec in [60,300,600,900]:
   for rate in [2,4,6,8,10]:
    for slow in [0,1]:
     p,state=track(r,main,sec,rate,slow,step,brake)
     yield dict(id=('B-' if brake else '')+f'{m}-{sec}-{rate}-{slow}',case=m,sec=sec,rate=rate,slow=slow,**dict(zip(['lon','lat','h','east','north','up'],state))),p
def init():
 assert abs(e.finish-18659.928)<1.e-6
 assert abs(press(h0)-C.P)<.001
 cache=list(prep(1.))
 assert len(cache)==160
 e.write('states',[d for d,_ in cache])
 return cache
cache=init()
extra=list(prep(1.,1))
e.write('braking',[d for d,p in extra])
cache.extend(extra)
def controls():
 rng=np.random.default_rng(235)
 q=rng.uniform(1.,3.,4096);a0=rng.uniform(-.02,.02,len(q))
 n=rng.uniform(.8,1.1,len(q));drag=.034*q+.051*n*n/q
 thrust=a0+drag;back=thrust-.034*q-.051*n*n/q
 assert abs(back-a0).max()<1e-13 and np.min(abs(np.roll(back,1)-a0))>1e-10
 h=rng.uniform(floor,h0,len(q));pr=press(h)
 hg=np.where(pr>press(11000.),f.pressure_height(pr),11000.-216.65*f.R/G*np.log(pr/press(11000.)))
 assert max(abs(h-hg))<1e-7
 assert np.min(abs(np.roll(h,1)-hg))>1e-9
 print('4096 acceleration and 4096 pressure inversions ok, no shuffled match')
controls()
def before(p,tail):
 t,h,P,T,V,tan,n2,qS=p
 b=tail+f.F*(t[-1]-t)/(t[-1]-t[0])
 for i in range(15):
  rate=s.burn(a,T,V,qS,f.Z+b,tan,n2)*cal
  v=cum(rate/3600,t,initial=0.)
  c=tail+v[-1]-v
  if abs(b-c).max()<1e-7:return f.F-c[0]
  b=c
 raise ValueError
def precompute():
 pre={};err=[]
 old={(r['case'],int(r['turn'])):float(r['boeing']) for r in e.read(root/'fuelanchor/roots.csv') if r['law']=='smooth' and r['initial']=='fixed' and r['overhead']=='0'}
 for r in e.read(root/'pressureheight/results.csv'):
  if not (r['mode']=='ray' and r['lat']=='-37.75' and r['n']=='960'):continue
  for sm in [0,1]:
   path,_=model(r,sm,2)
   label=r['w']+'_'+r['kind']
   for sec in [0,60,300,600,900]:
    end=f.end-sec
    p=tuple(np.r_[v[path[0]<end],np.interp(end,path[0],v)] for v in path)
    if not sec:
     assert abs(old[label,sm]-before(p,0))<1e-4
     continue
    tail=np.arange(0.,4001.,1000.)
    interp=CubicSpline(tail,[before(p,i)for i in tail])
    err.append(abs(interp(750)-before(p,750)))
    pre[label,sm,sec]=interp
 print('prior baseline endpoints validated, interpolation error kg',max(err));assert max(err)<.001
 return pre
def cost(path,cd,k,eff):
 t,h,P,T,V,tan,n2,qS=path
 b=np.zeros(len(t))
 for i in range(12):
  m=f.Z+b
  q=qS/(m*G)
  thrust=cd*q+k*n2/q+tan
  drag=cd*q+k/q
  rate=s.burn(a,T,V,qS,m)*np.maximum(0,thrust)/drag*cal*eff
  used=cum(rate/3600,t,initial=0)
  new=used[-1]-used
  if abs(b-new).max()<1e-7:break
  b=new
 assert i<11 and b[0]<4000
 cap=2*np.sqrt(cd*k)
 mach=V/np.sqrt(1.4*f.R*T)
 cas=C.a.kcas(mach,P)
 force=thrust/cap
 ratio=P/press(floor)
 need=force/ratio
 altneed=force/np.sqrt(ratio)
 return dict(burn=b[0],cas=np.max(cas),mach=np.max(mach),minforce=thrust.min(),peak=need.max(),alternate=altneed.max(),late=need[t>=t[0]+12].max(),relaxed=altneed[t>=t[0]+12].max(),kin=int(mach.max()<=.87 and cas.max()<=330 and thrust.min()>0))
def tests(table,pre):
 rows=[]
 for info,p in table:
  for cd,k in [(.034,.051),(.024,.047)]:
   for eff in [.8,1.,1.2]:
    v=cost(p,cd,k,eff)
    d=[pre[info['case'],sm,info['sec']](v['burn']).item() for sm in [0,1]]
    rows.append(dict(id=info['id'],sec=info['sec'],cd=cd,eff=eff,**v,d0=d[0],d1=d[1],nominal=v['kin']*int(v['peak']<=1),other=v['kin']*int(v['alternate']<=1),fuel=int(any(0<=x<=150 for x in d))))
 return rows
pre=precompute()
rows=tests(cache,pre);e.write('tests',rows)
for mode in ['','B-']:
 for sec in [60,300,600,900]:
  subset=[r for r in rows if r['sec']==sec and r['id'].startswith('B-')==bool(mode)]
  print(mode,sec,len(subset),'nom, alt, late, relaxed, fuel, joint, altjoint',*[sum(fn(r) for r in subset)for fn in [lambda r:r['nominal'],lambda r:r['other'],lambda r:r['kin']*(r['late']<=1),lambda r:r['kin']*(r['relaxed']<=1),lambda r:r['fuel'],lambda r:r['nominal']*r['fuel'],lambda r:r['other']*r['fuel']]])
fine=list(prep(.5))+list(prep(.5,1))
rows2=tests(fine,pre)
assert len(rows2)==len(rows)==1920
assert [r['id']for r in rows]==[r['id']for r in rows2]
for key in ['nominal','other','fuel','kin']:
 print(key,'fine changes',sum(r[key]!=s[key]for r,s in zip(rows,rows2)))
for key in ['peak','alternate','burn','d0','d1']:
 print(key,'max delta',max(abs(r[key]-s[key])for r,s in zip(rows,rows2)))
for k in ['h','up','east','north','lat','lon']:
 print(k,'state delta',max(abs(r[k]-s[k])for (r,_),(s,_)in zip(cache,fine)))
for table in [rows,rows2]:
 assert not any(r['other'] and r['fuel'] for r in table)
 for name in ['nominal','other']:
  subset=[r for r in table if r[name]]
  penalties=[r[k] for r in subset for k in ['d0','d1']]
  print(name,'min penalty',min(penalties),'hits 250 kg',sum(any(0<=r[k]<=250 for k in ['d0','d1'])for r in subset))
print('fine controls complete')
assert all(r[k]==s[k] for r,s in zip(rows,rows2) for k in ('nominal','other','fuel','kin'))
assert all(abs(r[k]-s[k])<.1 for r,s in zip(rows,rows2) for k in ('d0','d1','burn'))
assert len({info['id']for info,_ in cache})==320
