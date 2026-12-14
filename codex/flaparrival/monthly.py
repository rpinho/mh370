from westtracks import *
from scipy.io import netcdf_file
import datetime as dt
def field(which,keys):
 r,=[x for x in rows('../../reconcile/coordinator/source_only.csv')if x['name'].startswith(which)]
 p=Path(r['path'])
 assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256']
 with netcdf_file(p,'r',mmap=False)as f:
  v=f.variables
  x=v['longitude'].data.copy();y=v['latitude'].data.copy()
  t=v['time'].data[:12]/86400.-(dt.date(2014,3,8)-dt.date(1970,1,1)).days
  assert t[0]==8 and t[-1]>305 and min(np.diff(t))>=28
  a=np.stack([v[k].data[:12,0]for k in keys],axis=-1)
  a[a<=-99990]=np.nan
  assert np.nanmax(abs(a))<40 and np.array_equal(np.isnan(a[...,0]),np.isnan(a[...,1]))
  if which.startswith('ascat'):
   blank=np.isnan(a).all(axis=(1,2,3))
   assert list(np.flatnonzero(blank))==[2] and t[2]==69
   assert a.shape[1:3]==(249,461)
   assert (.65<np.isfinite(a[1]).mean()<.66)
   # No complete ASCAT series. Sensitivity drops both April and May.
   if 'bridge' in sys.argv:
    keep=np.r_[0,3:12];a=a[keep];t=t[keep]
    assert t[1]-t[0]==92
  missing=np.isnan(a).any(axis=0)
  print(which,t,missing[...,0].sum(),np.isnan(a[...,0]).any(0).sum()-np.isnan(a[...,0]).all(0).sum())
  a[:,missing]=np.nan
  return Grid(x,y,np.r_[0,t],np.concatenate([a[:1],a]))
o=field('soda_surface',('u','v'));ascat=field('ascat_wind',('x_wind','y_wind'))
coarse,ncep=load(Y/'ocean.npz');fine=ocean(11,1,1,[]);w=ncep
txt=text.replace('void track(float *pos,const Grid *a,const Grid *w,','void track(float *pos,const Grid *oa,const Grid *ow,int cut,const Grid *da,const Grid *dw,').replace('double d=begin+h*m;','const Grid *a=m<cut?oa:da,*w=m<cut?ow:dw; double d=begin+h*m;').replace('double u,v,f,g;int err','if(x<30||x>=122||y< -48||y>=4)return 1; double u,v,f,g;int err').replace('if(sample(w,q,x,y,&f,&g))return 1;','if(sample(w,q,x,y,&f,&g))return 3;')
with tempfile.TemporaryDirectory(dir='.')as tmp:
 dest=Path(tmp).resolve()/'stress.so';src=dest.with_suffix('.c');src.write_text(txt)
 subprocess.run(['cc','-O3','-ffp-contract=off','-shared','-fPIC',src,'-lm','-o',dest],check=True)
 s=c.CDLL(str(dest));s.track.argtypes=[FP,GP,GP,I]+lib.drift.argtypes;s.track.restype=None
base={(r['grid'],r['seed'],r['site']):r for r in rows('november.csv') if r['turn']=='0'and r['windage']=='0.012'}
rng=np.random.default_rng(2025)
for f in (o,ascat):
 x=rng.integers(90,f.nx-20,8192);y=rng.integers(20,f.ny-30,8192)
 for i,j in zip(x,y):
  e,q=sample(f,0,f.x0+i*f.dx,f.y0+j*f.dy)
  p=f.values[1,j,i]
  assert e==2 if np.isnan(p[0])else e==0 and np.array_equal(q,p)

source=Path('november.py').read_text()
body=source[source.index('mid='):source.index('if __name__')].replace('name,field,seed,windage,turn=item','name,field,wind,seed,cut=item;windage=.012;turn=0').replace('native.track(values.ctypes.data_as(FP),field,wind','s.track(values.ctypes.data_as(FP),fine if field is o else field,ncep,cut,field,wind').replace('(out[:,3]==1)','np.isin(out[:,3],[1,3])')
body=body[:body.index('  result.append')] + '''
  if name=='native':
   r=base[name,str(seed),label]
   assert float(r['retained'])==retained.mean()and float(r['water'])==ok.mean()
  result.append([name,cut,seed,label,ok.mean(),retained.mean(),(retained|exits).mean(),(out[:,3]==1).mean(),(out[:,3]==3).mean()])
 return result
'''
exec(body)
jobs=[(tag,a,b,seed,cut)for tag,a,b in [('native',fine,ncep),('coarse_as',coarse,ascat),('fine_as',fine,ascat),('soda_nc',o,ncep),('soda_as',o,ascat)]for seed in range(71311,71323)for cut in ([0,32] if tag!='native'else [0])]
with ThreadPoolExecutor(5)as pool:data=[q for z in pool.map(calc,jobs)for q in z]
prefix='bridge' if 'bridge' in sys.argv else 'monthly'
save(prefix,'case initial_steps seed site water retained upper exited wind_gap',data)
table=[]
for tag,cut in sorted(set((r[0],r[1])for r in data)):
 a,b=[np.array([r[4:]for r in data if r[0]==tag and r[1]==cut and r[3]==label])for label in ['A','SE']]
 assert a.shape==b.shape==(12,5)
 d=a[:,1]-b[:,1]
 row=[tag,cut,*np.round(np.r_[a.mean(0),b.mean(0),d.mean()]*100,4),sum(d>0)]
 table.append(row)
assert all(r[-1]==1 for r in data if r[0].endswith('_as')) if prefix=='monthly' else all(r[-1]<1 for r in data if r[0].endswith('_as'))
save(prefix+'check','case initial_steps waterA retainedA upperA exitA missingA waterSE retainedSE upperSE exitSE missingSE diff positive',table)
