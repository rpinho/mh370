from wind import *
rng=np.random.default_rng(1220)
logs=[]
def log(*v):
 line=' '.join(str(val)for val in v);logs.append(line);print(line,flush=True)
def embedded():
 a=read('20071022')[5:]
 lines=(raw/'official').read_text().splitlines()
 tests=np.array([list(map(float,t.split()))for t in lines if len(t.split())==8 and t.strip().startswith('17')])
 assert tests.shape==(30,8)
 for x,y,*expected in tests:
  t,s,d,r,z=map(int,a[:,int(y)-153,int(x)-41])
  actual=[6*t]+([-555]*5 if t==255 else [.2*s,1.5*d,r&1,0 if r==2 else -999,z*.02])
  assert np.allclose(expected,actual)
 log('official RSS 22 Oct 2007',len(tests),'vectors and fields agree')
def synth():
 n=100000
 codes=rng.integers(0,[241,251,241,251,251],size=(n,5))
 codes[:5,2]=[0,60,120,180,240];codes[:5,1]=50
 u,v,ok=decode(*codes.T)
 z=1j*np.exp(-1j*np.pi*codes[:,2]/120)*codes[:,1]/5
 assert ok.all() and np.allclose(u+1j*v,z)
 assert np.allclose(z[:5],[10j,10,-10j,-10,10j])
 wrong=np.abs(z-rng.permutation(z))
 assert np.median(wrong)>10
 codes[np.arange(n),rng.integers(0,5,n)]=rng.integers(251,256,n)
 assert not decode(*codes.T)[2].any()
 log(n,'valid synthetic directions recovered, all injected invalid codes rejected, shuffled median m/s',round(np.median(wrong),3))
def vec(n,p):return n[p+'u']+1j*n[p+'v']
def compare(x,y,tag):
 valid=np.isfinite(x)&np.isfinite(y)
 x=x[valid];y=y[valid]
 d=abs(x-y)
 log(tag,'n',len(x),'bias u,v / vector median p90 rms',*[f'{i:.3f}'for i in ((x-y).real.mean(),(x-y).imag.mean(),np.median(d),np.percentile(d,90),np.sqrt((d*d).mean()))])
def loadalt(m):
 days=calendar.monthrange(2014,m)[1]
 ids=rng.choice(248*460,8192,replace=False)
 iy,ix=np.unravel_index(ids,(248,460))
 full=(iy+152)*1440+ix+40
 daydata=[]
 for day in range(1,days+1):
  parts=[]
  for p in ('','B'):
   z=np.frombuffer(gzip.open(raw/f'{p}2014{m:02d}{day:02d}.gz','rb').read(),dtype='u1')
   vars=np.array([z[full+i*720*1440]for i in range(10)]).reshape(2,5,-1)
   parts.append(vars)
  daydata.append(np.concatenate(parts))
 arr=np.stack(daydata)
 t,s,d,r,h=np.moveaxis(arr,2,0).astype(int)
 valid=(t*6<=1440)&(s*.2<=50)&(d*1.5<=360)&(h*.02<=5)&(r<251)
 zd=1j*np.exp(-1j*np.pi*d/120)*s/5
 data=np.load(f'2014{m:02d}.npz')
 log('month',m,'sample valid median local solar hours per satellite/pass',*[f'{np.median(((t[:,k]*.1+lon[ix]/15)%24)[valid[:,k]]):.2f}'for k in range(4)])
 for prefix,flags in [('',r==2),('dry_',np.isin(r,[0,2])),('any_',True)]:
  mask=valid&flags
  n=mask.sum(axis=1)
  nd=(n>0).sum(axis=0)
  assert np.array_equal(data[prefix+'days'][iy,ix],nd)
  assert np.array_equal(data[prefix+'nobs'][iy,ix],n.sum(axis=0))
  good=nd>=days/2
  good&=mask[:,[0,2]].sum(axis=(0,1))>=4
  good&=mask[:,[1,3]].sum(axis=(0,1))>=4
  for b in np.array_split(np.arange(30),3):
   v=n[b[0]:(b[-1]+1 if b[0]<20 else days)]
   good&=(v>0).sum(axis=0)>=4
  avg=np.where(mask,zd,0j).sum(axis=1)/np.maximum(n,1)
  monthly=avg.sum(axis=0)/np.maximum(nd,1)
  ref=vec(data,prefix)[iy,ix]
  assert np.array_equal(np.isfinite(ref),good)
  assert np.max(abs(ref[good]-monthly[good]))<2e-6
 for k,p in enumerate(('','B')):
  # archived monthly vectors have separate scalar-speed and angular means
  sp,di,rr,so=read(f'{p}2014{m:02d}').astype(int)[:,iy,ix]
  sel=slice(2*k,2*k+2)
  n=valid[:,sel].sum(axis=(0,1))
  z=np.where(valid[:,sel],zd[:,sel],0j)
  monthly=z.sum(axis=(0,1))/np.maximum(n,1)
  speed=abs(z).sum(axis=(0,1))/np.maximum(n,1)
  ok=(sp<=250)&(di<=240)&(n>=20)&(np.abs(monthly)>=2)
  diff=np.abs(np.angle(monthly[ok]*np.conj(1j*np.exp(-1j*np.pi*di[ok]/120)),deg=True))
  err=np.abs(speed[ok]-sp[ok]/5)
  log('RSS monthly consistency',p or 'A',int(ok.sum()),'direction deg median p90, scalar m/s median p90',*[f'{v:.3f}'for v in (*np.percentile(diff,[50,90]),*np.percentile(err,[50,90]))])
  assert np.median(diff)<3 and np.median(err)<.5
 for p,q in [('', 'dry_'),('dry_', 'any_'),('a_diag_','b_diag_'),('am_diag_','pm_diag_')]:compare(vec(data,p),vec(data,q),f"{p or 'strict'} v {q}")
 compare(vec(data,''),data['u_obs']+1j*data['v_obs'],'day vs pass weighted')
if __name__=='__main__':
 embedded();synth()
 for month in (5,3,4,6):loadalt(month)
 Path('audit.txt').write_text('\n'.join(logs)+'\n')
