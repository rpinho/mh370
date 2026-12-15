from polar import *
from pyproj import Geod,Transformer
g=Geod(ellps='WGS84');center=sites['13102']
def lab():
 rng=np.random.default_rng(4292);n=4096
 angle=rng.uniform(-180,180,n);km=rng.uniform(.1,40,n)
 tr=Transformer.from_crs(4326,f'+proj=aeqd +lon_0={center[0]} +lat_0={center[1]} +datum=WGS84 +units=km',always_xy=True)
 a,b=tr.transform(*g.fwd(np.full(n,center[0]),np.full(n,center[1]),angle,km*1000)[:2])
 expected=np.stack((np.sin(np.radians(angle)),np.cos(np.radians(angle))))*km
 assert abs(expected-np.stack([a,b])).max()<1e-7
 assert sum(abs(a-expected[0,rng.permutation(n)])<1e-6)<10
 for mode,c,l in [('DST',[18040,252,18400,182,18380,-2],[29,7,63,13,43,13]),('alternative',[18040,252,18422,182,18387,-2],[29,7,94,13,30,13])]:
  z=rng.uniform(-.6,.6,(n,6));data=c+z*l
  assert max(score(data,mode))<=1
  assert min(score(data[:,::-1],mode))>1
  bad=data.copy();bad[:,1]+=16;assert min(score(bad,mode))>1
 print('Passed projections and residual controls',n,flush=True)
def bearing():
 def projected(h):
  p=g.fwd(*center,h,1000.)[:2]
  return obs(0.,*p,1900.,0.,0.,0.)[0]
 e=projected(90)-projected(270);n=projected(0)-projected(180)
 return int(round(np.degrees(np.arctan2(e,n))))%360
def run():
 fields=winds()
 tr,diag=build(200,217,step=.1,poststep=.15,hold_override=34,slope=1.)
 assert diag[-1]
 def test(p,skip):
  a=np.array([fly(fields[k],p,tr,np.array([275.]),skip=skip,passes=3)[0][0]for k in ['ERA5','R1','R2']])
  arr=np.stack([score(a,m)for m in ['DST','alternative']])
  return [round(float(arr.max()),6),*[round(float(x),6)for x in arr.flatten()]]
 h=bearing();print('normal',h,flush=True)
 samples=[(r['id'],(float(r['lon']),float(r['lat']))) for r in rows('samples.csv')if r['old_keep']=='1']
 assert len(samples)==17
 head='score era_dst r1_dst r2_dst era_alt r1_alt r2_alt'.split()
 with open('fixed.csv','w')as f:
  w=csv.writer(f);w.writerow(['target','skip',*head])
  assert len(set(k for k,p in samples))==17 and "12062" in [k for k,p in samples]
  for k,p in samples+[("A",sites["A"])]:
   for skip in [8,1]:w.writerow([k,skip,*test(p,skip)])
 with open('spokes.csv','w')as f:
  w=csv.writer(f);w.writerow(['az','km','skip',*head])
  for az in sorted(set(range(0,360,45))|{(h+j)%360 for j in range(0,360,90)}):
   vals=[]
   for d in range(41):
    p=g.fwd(*center,az,d*1000.)[:2];s=test(p,8);w.writerow([az,d,8,*s]);vals.append(s[0]<=1)
   assert vals[0]
   limit=vals.index(False) if False in vals else 41
   for d in (range(41) if az in [48,138,228,318] else [limit-1,limit]):
    if d<=40:
     p=g.fwd(*center,az,d*1000.)[:2];s=test(p,1);w.writerow([az,d,1,*s]);assert (s[0]<=1)==vals[d]
   print(az,limit-1,sum(vals)-1,flush=True)
if __name__=='__main__':lab();run()
