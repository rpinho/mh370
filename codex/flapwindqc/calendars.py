import numpy as np,datetime as dt,h5py
from pathlib import Path
a=np.load('../../flapnative/src/ocean.npz')
labels=[dt.datetime(2014,3,8)+dt.timedelta(days=float(v))for v in a['wndt']]
window=[i for i,d in enumerate(labels) if dt.datetime(2014,3,6)<=d<dt.datetime(2015,8,1)]
out=[]
rng=np.random.default_rng(7401)
for var in ('uwnd','vwnd'):
 for yr in (2014,2015):
  ix=[i for i in window if labels[i].year==yr]
  with h5py.File(f'../raw/{var}.10m.gauss.{yr}.nc')as f:
   dates=[dt.datetime(1800,1,1)+dt.timedelta(hours=float(t))for t in f['time'][:]]
   x0,y0=list(f['lon'][:]),list(f['lat'][:])
   ids=np.array([dates.index(labels[i])for i in ix])
   x=np.array([x0.index(float(v))for v in a['wndx']])
   y=np.array([y0.index(float(v))for v in a['wndy']])
   j=rng.integers(0,len(y),12000);k=rng.integers(0,len(x),12000);p=rng.integers(0,len(ix),12000)
   raw=f[var][:]
   z=raw[ids[p],y[j],x[k]]
   stored=a[var][np.array(ix)[p],j,k]*.1
   assert np.max(abs(z-stored))<1.1e-5
   count=np.mean(np.abs(z-stored[rng.permutation(len(z))])<.05)
   assert count<.03
   out.append(f'{yr} {var} 12000 independent calendar, grid and packed scalar checks passed. Shuffled chance match {count:.5f}.')
Path('calendars.txt').write_text('\n'.join(out)+'\n')
