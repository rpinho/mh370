from audit import *
import re
from validationfetch import manifest
web=(raw/'ws').read_text()
assert sorted(set(range(1,32))-set(map(int,re.findall(r"wsat_201405([0-9]{2})v7\.0\.1.gz",web))))==[11,12,13]
allobs=[]
x=load(5)
t,s,d,r,z=np.moveaxis(x,2,0)
u,v,ok=decode(t,s,d,r,z)
good=ok&((r==0)|(r==2))
full=np.load('201405.npz')
for j in range(1,32):
 if j in (11,12,13):
  allobs.append(np.full((2,248,460),np.nan+0j));continue
 a=read(f'W201405{j:02d}').reshape(2,9,248,460)
 q,w,e=a[:,0],a[:,7],a[:,8]
 # Rain-free with simultaneous WDIR retrieval and valid time
 m=(q<=240)&(w<=250)&(e<=240)&(a[:,6]==0)
 allobs.append(np.where(m,(w*.2)*1j*np.exp(-1j*np.pi*e/120),np.nan+0j))
ws=np.stack(allobs)
def daymean(a):
 n=np.isfinite(a).sum(axis=1)
 return np.where(n,np.nansum(a,axis=1)/np.maximum(n,1),np.nan+0j)
def average(a,threshold):
 n=np.isfinite(a).sum(axis=0);return n,np.where(n>=threshold,np.nansum(a,axis=0)/np.maximum(n,1),np.nan+0j)
wd=daymean(ws);ad=daymean(np.where(good,u+1j*v,np.nan+0j))
n,w=average(wd,16)
log('unavailable dates 11,12,13. WindSat days across observed ASCAT cells q10/50/90',np.percentile(n[full['observed']],[10,50,90]))
compare(w,vec(full,'dry_'),'monthly WindSat >=16 days vs dry ASCAT')
compare(w,vec(full,''),'monthly WindSat >=16 days vs strict ASCAT')
k=np.isfinite(wd)&np.isfinite(ad)
both,ww=average(np.where(k,wd,np.nan+0j),16)
_,aa=average(np.where(k,ad,np.nan+0j),16)
compare(ww,aa,'monthly same dates >=16')
match=np.isfinite(ww)&np.isfinite(aa)
assert match.sum()>1000
yy=aa[match];xx=ww[match]
den=np.abs(xx)*np.abs(yy)
high=den>4
angle=np.abs(np.angle(xx[high]*yy[high].conj(),deg=True))
log('median absolute angle deg, product magnitude >4',round(np.median(angle),3),'sample',len(angle))
direct=np.median(abs(xx-yy))
other=[np.median(abs(xx-zz))for zz in (-yy,rng.permutation(yy),1j*yy)]
log('median paired vs reverse, permutation, rotate',*[f'{a:.3f}'for a in [direct]+other])
assert direct<min(other)*.5
exports=dict(lon=lon,lat=lat,days=n.astype('u1'),matched_days=both.astype('u1'))
for prefix,wind,days in (('',w,n),('matched_windsat_',ww,both),('matched_ascat_',aa,both)):
 valid=(days>=16)&np.isfinite(wind)
 for name,comp in (('u',wind.real),('v',wind.imag)):
  exports[prefix+name]=np.where(valid,comp,np.nan).astype('f4')
# Permanent regression: np.nan + 0j has finite imaginary part.
# Force pairwise missing masks before export, even for such a sentinel.
target=Path('windsat201405.npz')
stage=target.with_suffix('.new.npz')
np.savez_compressed(stage,**exports)
with np.load(stage)as checked:
 for prefix,days in (('',n),('matched_windsat_',both),('matched_ascat_',both)):
  for name in ('u','v'):
   assert np.array_equal(np.isfinite(checked[prefix+name]),days>=16)
   assert np.isnan(checked[prefix+name][days<16]).all()
  log(prefix or 'windsat','finite pair count',int((days>=16).sum()))
stage.replace(target)
Path('cross.txt').write_text('\n'.join(logs)+'\n')
