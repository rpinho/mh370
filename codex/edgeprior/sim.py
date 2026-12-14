from geometry import *
import zipfile,hashlib
from pathlib import Path
def slopes(h,width):
 return np.arange(len(h)-width)+width/2,(h[:-width]-h[width:])*(60/width)
def pairs(t,r,lag):
 return (r[lag:]>=14600)&(r[lag:]<=25000)&(r[:-lag]>=3800)&(r[:-lag]<=14200)
def controls():
 rng=np.random.default_rng(841)
 for i in range(4096):
  n=int(rng.integers(35,85));j=int(rng.integers(3,n-15))
  r=np.zeros(n)
  r[j:j+2]=rng.uniform(4000,9000);r[j+8:j+10]=rng.uniform(15000,22500)
  h=40000-np.r_[0,np.cumsum(r/60)]
  t,v=slopes(h,2)
  assert pairs(t,v,8).sum()==1 and t[8:][pairs(t,v,8)][0]==j+9
  assert not pairs(t,v,5).any() and not pairs(t,-v,8).any()
  u=rng.normal(size=2)*500;w=rng.uniform(0,np.pi*2);d=rng.uniform(1,48)
  q=u+d*np.r_[np.sin(w),np.cos(w)]
  assert abs(np.hypot(*(u-q))-d)<1e-10 and not np.isclose(np.hypot(*(u-q-150)),d)
 print('4096 mixed descent interval and shifted-position controls')
def analyze():
 controls()
 assert hashlib.sha256(Path('boeing.zip').read_bytes()).hexdigest()=='e400ac73478dff8698cd344a69d7969804f6adb0eb2121d5cacd3b58d63111db'
 sim=zipfile.ZipFile('boeing.zip')
 assert len(sim.namelist())==10
 data=read('offsets');focus=[r for r in data if int(r['selected'])]
 minimum_time=min(float(r['from1_s'])for r in focus)
 min_d=min(float(q['from1_nm'])for q in focus)
 full_time=min(float(q['from1_s'])for q in data)
 print('min time and distance',minimum_time,min_d)
 cases=[];bins=[];samples=[];count=0
 for i in range(1,11):
  name=f'Case {i:02}.csv'
  a=np.loadtxt(sim.open(name),delimiter=',',skiprows=1)
  b=np.array([list(map(float,line.split(b',')))for line in sim.read(name).splitlines()[1:]])
  assert np.array_equal(a,b)
  t,x,y,h=a.T
  assert np.array_equal(t,np.arange(len(t))) and min(h)>0 and max(h)<41000
  count+=len(t)
  c=dict(case=i,n=len(t),final_t=t[-1],end_ft=h[-1],min_ft=min(h),last_fpm=(h[-2]-h[-1])*60)
  for width in [1,2,4]:
   u,v=slopes(h,width)
   if width==2:assert np.array_equal(v,-np.gradient(h)[1:-1]*60)
   remaining=t[-1]-u
   nm_end=np.hypot(x[-1]-np.interp(u,t,x),y[-1]-np.interp(u,t,y))
   # Time and distance from every sample to the last record. The reference clock is unknown.
   for low in [10000,12000,14600,15000]:
    eligible=v>=low
    bins.append(dict(case=i,width=width,low=low,n=int(sum(eligible)),max_remaining=max(remaining[eligible],default=-1.),max_nm=max(nm_end[eligible],default=-1.),lags7_9=int(sum(pairs(u,v,j).sum() for j in [7,8,9])) if low==14600 else ''))
   if width!=2:continue
   match=np.flatnonzero(pairs(u,v,8))+8
   high=np.flatnonzero(v>=14600)
   c.update(peak=max(v),peak_557=max(v[remaining>=minimum_time],default=-1.),peak_497=max(v[remaining+60>=minimum_time],default=-1.),peak_all60=max(v[remaining+60>=full_time],default=-1.),n_match=len(match))
   # Two-second centered slopes interpolated to a 0.05 s lattice test actual 8.027 s interval.
   new=np.arange(1+8.027,t[-1]-1,.05);w=np.interp(new,u,v);w0=np.interp(new-8.027,u,v)
   ok=(w>=14600)&(w<=25000)&(w0>=3800)&(w0<=14200)
   c['interp_max']=max(t[-1]-new[ok],default=-1.)
   if len(match):
    j=match[0];at=int(u[j])
    c.update(first=at,ft=h[at],v0=v[j-8],v1=v[j],s_end=remaining[j],distance_nm=nm_end[j],max_dist_nm=max(nm_end[match]),recover_min_fpm=min(v[j:]),recover_31=v[j+31] if j+31<len(v) else '',linear_s=h[-1]*60/c['last_fpm'] if c['last_fpm']>0 else '',needed_tail_s=minimum_time-remaining[j],needed_tail_nm=min_d-max(nm_end[match]))
    for k in match:
     sec=int(u[k])
     samples.append(dict(case=i,sec=sec,remaining=remaining[k],h_ft=h[sec],v0_fpm=v[k-8],v1_fpm=v[k],delta_fpm=v[k]-v[k-8],distance_nm=nm_end[k],closest_rates=min(max(abs(v[k]-float(q['rate1_fpm'])),abs(v[k-8]-float(q['rate0_fpm']))) for q in focus)))
   cases.append(c)
 print('samples',count);assert count==15669
 for z in cases:
  print(*[round(float(w),3)if w!=''else '---' for w in z.values()])
 for width in [1,2,4]:
  for threshold in [10000,12000,14600,15000]:
   r=[q for q in bins if q['width']==width and q['low']==threshold]
   print('width, threshold, cases, max remaining s, NM',width,threshold,sum(bool(q['n']) for q in r),max(q['max_remaining']for q in r),round(max(q['max_nm']for q in r),3))
 print('matches',len(samples),'max s, NM, ft',*[round(max(q[k]for q in samples),3)for k in ['remaining','distance_nm','h_ft']])
 print('closest rate box fpm',min(r['closest_rates']for r in samples))
 print('peak ignoring final 60 s',max(q['peak_497']for q in cases))
 print('max elapsed between pair and last nominal plus linear',max(q['s_end']+q['linear_s']for q in cases if q['n_match']))
 assert max(q['peak_all60']for q in cases)<14600
 assert max(q['interp_max']for q in cases)<minimum_time-60
 names={key:None for q in cases for key in list(q)}
 save('cases',[dict(names,**q)for q in cases]);save('bins',bins);save('windows',samples)
if __name__=='__main__':analyze()
