from pathlib import Path
import numpy as np,h5py,datetime as dt
raw=Path('../raw')
def source(k):
 f=h5py.File(raw/f'{k}.10m.gauss.2014.nc')
 assert f.attrs['dataset_title']==b'NCEP-NCAR Reanalysis 1'
 assert f[k].attrs['units']==b'm/s' and f[k].attrs['level_desc']==b'10 m' and f[k].attrs['statistic']==b'Individual Obs'
 assert f['time'].attrs['units']==b'hours since 1800-01-01 00:00:0.0'
 assert f['lat'].attrs['units']==b'degrees_north' and f['lon'].attrs['units']==b'degrees_east'
 t=np.datetime64('1800-01-01')+f['time'][:].astype('timedelta64[h]')
 assert np.array_equal(t,np.arange(np.datetime64('2014-01-01T00'),np.datetime64('2015-01-01T00'),np.timedelta64(6,'h')))
 return f,t
def stored():
 return np.load('../../flapnative/src/ocean.npz')
def verify():
 lines=[]
 a=stored()
 for k in ['uwnd','vwnd']:
  f,t=source(k)
  xx,yy=f['lon'][:],f['lat'][:]
  x=np.flatnonzero(np.isin(xx,a['wndx']));y=np.flatnonzero(np.isin(yy,a['wndy']))
  assert np.array_equal(a['wndx'],xx[x]) and np.array_equal(a['wndy'],yy[y][::-1])
  assert np.all(np.diff(x)==1) and np.all(np.diff(y)==1)
  z=f[k][:,y[0]:y[-1]+1,x[0]:x[-1]+1][:,::-1].astype('f8')
  w=a[k].astype('f8')*.1
  # Infer first instant from minimum RMSE over entire independent archive.
  diff=np.mean((z-w[0])**2,axis=(1,2))**.5
  start=diff.argmin()
  assert t[start]==np.datetime64('2014-03-06T00')
  base=t[start]-np.timedelta64(int(a['wndt'][0]*24),'h')
  assert base==np.datetime64('2014-03-08T00')
  assert np.all(np.diff(a['wndt'])==.5)
  rawidx=(a['wndt']*24+(base-t[0])/np.timedelta64(1,'h'))/6
  assert (rawidx==np.rint(rawidx)).all()
  ids=rawidx.astype(int)
  avail=ids<len(t);wk=np.arange(len(ids))[avail]
  may=(t[ids[avail]]>=np.datetime64('2014-05-01'))&(t[ids[avail]]<np.datetime64('2014-06-01'))
  i=wk[may];j=ids[i]
  assert len(i)==62 and np.array_equal(i,np.arange(112,174))
  assert np.max(abs(z[ids[avail]]-w[avail]))<1e-5
  assert np.array_equal(np.rint(z[j]*10),a[k][i])
  err=abs(z[j]-w[i])
  lines.append(f'{k} stored {i[0]}..{i[-1]}, first {t[j[0]]}, last {t[j[-1]]}. {err.size} May values, max abs error {err.max():.9f}, all rounded identical. {len(wk)} matching 2014 frames, base {base}.')
  def rms(q):return np.sqrt(np.mean((w[i]-q)**2))
  for label,jj in [('minus12',j-2),('minus6',j-1),('plus6',j+1),('plus12',j+2)]:
   result=rms(z[jj]);assert result>1;lines.append(f'{k} {label}h RMSE {result:.4f}')
  for label,zz in [('flipY',z[j,::-1]),('flipX',z[j,:,::-1]),('sign',-z[j]),('swapped',a['uwnd' if k=='vwnd' else 'vwnd'][i]/10)]:
   result=rms(zz);assert result>1;lines.append(f'{k} {label} RMSE {result:.4f}')
  # Scalar double-check via independent datetime and point indexing
  rng=np.random.default_rng(302)
  for p,r,c in zip(rng.choice(i,4096),rng.integers(0,len(y),4096),rng.integers(0,len(x),4096)):
   date=dt.datetime(2014,3,8)+dt.timedelta(days=float(a['wndt'][p]))
   ind=int((date-dt.datetime(2014,1,1)).total_seconds()/21600)
   assert abs(float(f[k][ind,y[-1-r],x[c]])-w[p,r,c])<1e-5
  f.close()
 Path('native.txt').write_text('\n'.join(lines)+'\n')
 print('\n'.join(lines))
if __name__=='__main__':verify()
