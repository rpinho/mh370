from pathlib import Path
import os,sys,csv
dest=Path.cwd();root=Path(os.environ['MH_ROOT'])
sys.path.insert(0,str(root/'poweredjoin'))
import join as j
import numpy as np
raw=[q.split()for q in Path('raw.txt').read_text().splitlines()]
F,G=[float(r[2])for r in raw[-2:]]
assert [F,G]==[182,-2]
def states(t0):
 row={k:(v if k=='id' else float(v)) for k,v in t0.items()}
 grid=j.sc.settings()
 s=np.repeat(j.begin(row)[:,None],len(grid),axis=1)
 ok=np.ones(len(grid),dtype=bool)
 def step(t,delta):
  nonlocal s,ok
  a,(mach,cas,n,cl,V,sink)=j.diff(t,s,12,grid,row)
  ok&=(mach<=.87)&(cas<=330)&(n>=0)&(n<=2)&(cl<=1.2)&(s[0]>0)
  if delta:
   b=j.diff(t+delta/2,s+delta/2*a,12,grid,row)[0]
   s[:,ok]+=b[:,ok]*delta
  return sink
 for t in range(-120,0):step(t,1.)
 x0=step(0,0)
 t0,f=j.sc.obs(s,0,x0)
 sub=np.linspace(0,8.027,17)
 for l,r in zip(sub,sub[1:]):step(l,r-l)
 x1=step(8.027,0)
 t1,g=j.sc.obs(s,8.027,x1)
 lim,alt,*_=j.sc.scores(t0,t1,f,g)
 return np.c_[np.arange(len(grid))[ok],np.maximum(lim,alt)[ok],f[ok],g[ok],x0[ok],x1[ok]]
def fits(r,s,nlo,nhi,lo=17,hi=130):
 # r = measured frequency minus steady predicted at request, s = same at ack.
 # 0 <= request shift minus ack shift <= 6
 lower=np.maximum.reduce([s-nhi,r-nhi-6,np.full_like(r,lo)])
 upper=np.minimum.reduce([s-nlo,r-nlo,np.full_like(r,hi)])
 return lower<=upper,lower,upper
def controls():
 rng=np.random.default_rng(11980)
 n=4096
 q=rng.uniform(17,130,n)
 d=rng.uniform(0,6,n)
 m,n1=rng.uniform(-13,13,(2,n))
 ok,low,high=fits(q+d+m,q+n1,-13,13)
 assert ok.all() and (low<=q).all()and(high>=q).all()
 assert not fits(q+d+60,q,-13,13)[0].any()
 assert not fits(q-60,q,-13,13)[0].any()
 h=rng.uniform(17,30,n);k=rng.uniform(102,130,n)
 assert not fits(np.r_[h,k],np.r_[k,h],-13,13)[0].any()
 print('4096 positive and 16384 negative control pairs verified')
 # Independent direct endpoint and interval intersections for arbitrary residuals.
 for u,v in [(-13,13),(-28,18),(-6.5,6.5)]:
  r,s=rng.uniform(-50,200,(2,n))
  ref=[]
  for x,y in zip(r,s):
   p=max(17,x-v);q=min(136,x-u);a=max(17,y-v);b=min(130,y-u)
   ref.append(a<=b and p<=q and max(0,p-b)<=min(6,q-a))
  assert np.array_equal(ref,fits(r,s,u,v)[0])
 print('12288 independent interval checks')
def audit(label,A):
 idx,lim,f,g,s0,s1=A.T
 r=F-f;s=G-g
 for eps,u,v in [(1,-13,13),(.5,-6.5,6.5),(1,-28,18)]:
  d=lim<=eps
  no=d&(r>=u)&(r<=v)&(s>=u)&(s<=v)
  ok,lower,upper=fits(r,s,u,v)
  ok&=d
  early=fits(r,s,u,v,104.9328,120.8095)[0]&d
  print(label,eps,u,v,'total',len(lim),'timing',int(d.sum()),'none',int(no.sum()),'coupled',int(ok.sum()),'intersection',int((ok&no).sum()),'early',int(early.sum()))
  if ok.any():
   print('ack Hz and sink ranges m/s',np.round([min(lower[ok]),max(upper[ok]),min(s0[ok]),max(s0[ok]),min(s1[ok]),max(s1[ok])],3))
  if eps==1 and u==-13:
   for k in (0,5,10,17,30,61,105):
    n=(r>=u+k)&(r<=v+k)&(s>=u+k)&(s<=v+k)
    print(k,int((n&d).sum()),end='; ')
   print()
controls()
os.chdir(root/"routeweather")
loss=list(csv.DictReader(open(root/'poweredjoin/loss.csv')))
batches=[states(r) for r in loss]
a=np.vstack(batches)
for name,width,count in [('profiles',6.5,262),('overlap',13,30)]:
 records=[]
 for row,ss in zip(loss,batches):
  i,d,f,g,u,v=ss.T
  ok,low,high=fits(F-f,G-g,-width,width)
  if name=='overlap':ok&=(abs(f-F)<=13)&(abs(g-G)<=13)
  for k in np.flatnonzero(ok&(d<=width/13)):
   ack=(low[k]+high[k])/2
   req=(max(ack,F-f[k]-width)+min(ack+6,F-f[k]+width))/2
   assert 17<=ack<=130 and -1e-9<=req-ack<=6+1e-9 and max(abs(f[k]+req-F),abs(g[k]+ack-G))<=width+1e-9
   records.append([row['id'],12,int(i[k]),*j.sc.settings()[int(i[k])],*[round(float(x[k]),7)for x in (f,g,d,u,v,low,high)],round(req,7),round(ack,7)])
 assert len(records)==count
 with (dest/(name+'.csv')).open('w') as output:
  wr=csv.writer(output,lineterminator='\n');wr.writerow('id tau i flat a b f0 f1 timing sink0 sink1 ack_min ack_max request_example ack_example'.split());wr.writerows(records)
assert len(loss)*len(j.sc.settings())==7816
assert sum((a[:,1]<=1)&(abs(a[:,2]-F)<=13)&(abs(a[:,3]-G)<=13))==255
assert sum((a[:,1]<=.5)&(abs(a[:,2]-F)<=6.5)&(abs(a[:,3]-G)<=6.5))==39
audit('all',a)
v=np.array([[float(r[key])for key in ('i','dst','f0','f1','sink0','sink1')]for r in csv.DictReader(open(root/'poweredjoin/verified.csv'))if r['tau']=='12' and r['tight']==r['passed']=='1'])
assert len(v)==39
audit('selected',v)
print('coupled implied drop Hz without noise',F-G-6,F-G,'with independent bounded noise',F-G-6-(18+28),F-G+(18+28))
