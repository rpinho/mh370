import csv,numpy as np
from pathlib import Path
z=np.load(Path('INPUTS.sha256').read_text().strip().splitlines()[-1].split('  ')[1])
a=np.load('../tracks.npz');info,end,xy=(a[k]for k in ('info','end','xy'))
assert np.allclose(np.diff(z['times']),86400) and z['times'][0]%86400==43200
obs=[r for r in csv.DictReader(open('../../marksstref/usf/Isotope_day2.csv'))if r['date']]
days=np.searchsorted(z['dates'],[r['date'] for r in obs])
assert (z['dates'][days]==[r['date']for r in obs]).all() and len(days)==49 and days[-1]==507 and np.all(days-days[0]==[int(r['days2-25'])for r in obs])
T=np.array([float(r['temp'])for r in obs])
def interp(s,day,x,y):
 i,j=[np.floor(np.nan_to_num(u,nan=-1)).astype(int)for u in (x,y)]
 ok=(i>=0)&(j>=0)&(i<s.shape[2]-1)&(j<s.shape[1]-1)
 i=np.where(ok,i,0);j=np.where(ok,j,0)
 dx=x-i;dy=y-j
 return np.where(ok,(1-dy)*((1-dx)*s[day,j,i]+dx*s[day,j,i+1])+dy*((1-dx)*s[day,j+1,i]+dx*s[day,j+1,i+1]),np.nan)
def score(e):return np.sqrt((e**2).mean(1)),e.std(1)
rng=np.random.default_rng(307)
y,x=np.mgrid[:31,:39]
t=np.arange(4)[:,None,None]
s=2*x+3*y+t*7.
xx,yy=rng.random((2,4096))*29
dd=rng.integers(0,4,len(xx))
assert np.max(abs(interp(s,dd,xx,yy)-(2*xx+3*yy+dd*7)))<1e-10
s[0,0,0]=np.nan
assert np.isnan(interp(s,0,np.array([-.1,.5,39,np.nan]),np.ones(4)*.5)).all()
injected=T+rng.normal(0,.1,(4096,len(T)))+rng.normal(0,1,(4096,1))
e=score(injected-T)[1];null=score(rng.permuted(injected,axis=1)-T)[1]
assert (e<.25).all() and (null>.25).all()
print('4096 interpolation, injected and scrambled profiles each. Centered RMS maxima injected, minimum scrambled',e.max(),null.min())
def km(arr):
 x,y=arr.T
 return 111.19508*np.hypot((x-55.5)*np.cos(np.deg2rad((y-21.1)*.5)),y+21.1)
assert np.all(end[:,6]<=100)
out=[]
for scale in [1,.75,1.25]:
 d=507-np.rint(scale*(507-days)).astype(int)
 x,y=np.moveaxis(xy[:,d],2,0)
 s=interp(z['sst'],d,(x-45.125)*2,(y+44.875)*2)
 rms,center=score(s-T)
 rev=score(s-T[::-1])[1]
 ok=np.isfinite(rms)
 for tag,keep in [('late',np.ones(len(s),bool)),('final',km(xy[:,-1])<=100)]:
  for grid,law,region in sorted(set(map(tuple,info[:,[0,1,3]]))):
   q=keep&(info[:,0]==grid)&(info[:,1]==law)&(info[:,3]==region)
   use=q&ok
   def med(a):return round(float(np.median(a[use])),4) if use.any() else ''
   out.append([scale,tag,grid,law,region,q.sum(),(q&np.isfinite(x[:,-1])).sum(),use.sum(),med(rms),med(center),med(rev),sum(use&(rms<=1)),sum(use&(rms<=2)),sum(use&(center<=1)),sum(use&(center<rev))])
with open('summary.csv','w')as fd:
 w=csv.writer(fd,lineterminator='\n')
 w.writerow('scale select current law region approaches live complete rms centered reversed under1 under2 center1 beatReversed'.split());w.writerows(out)
