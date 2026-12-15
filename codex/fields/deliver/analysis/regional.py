"""Test FE0086 and FD0078 against non-overlapping 100 m apertures on nearby flatter seabed."""
from sweep import *
from tags import pages
from functools import lru_cache
def relief(name,lon,lat):
 path=home.parent/'records'/'grid'
 d=path.with_suffix('.tif').read_bytes()
 T=next(pages(str(path)));x0,y0=T[33922][3:5];p=T[33550][0];n=(int(T[256][0])+511)//512
 tr=pyproj.Transformer.from_crs(4326,3857,always_xy=True)
 @lru_cache(maxsize=64)
 def tile(b):
  off,size=int(T[324][b]),int(T[325][b])
  return np.frombuffer(zlib.decompress(d[off:off+size]),dtype='<f4').reshape((512,512))
 U,V=tr.transform(np.array([lon.min(),lon.max()]),np.array([lat.min(),lat.max()]))
 i=np.arange(int((U.min()-x0)//p)-4,int((U.max()-x0)//p)+5)
 j=np.arange(int((y0-V.max())//p)-4,int((y0-V.min())//p)+5)
 z=np.array([[tile(v//512*n+u//512)[v%512,u%512] for u in i] for v in j])
 z[z< -1e30]=np.nan
 L,B=tr.transform(*np.meshgrid(x0+(i+.5)*p,y0-(j+.5)*p),direction='INVERSE')
 np.savez_compressed(name+'_grid.npz',lon=L,lat=B,z=z)
def run():
 rows=[]
 for name,z,X,Y,lon,lat in rectangles():
  if name not in ('FE0086','FD0078'):continue
  if not Path(name+'_grid.npz').exists():relief(name,lon,lat)
  a,b,_=contacts[name]
  ex=X[1]/(lon[1]-lon[0]);ey=Y[1]/(lat[1]-lat[0]);X=(lon-a)*ex;Y=(lat-b)*ey
  with np.load(name+'_grid.npz') as f:lx,ly,h=(f['lon']-a)*ex,(f['lat']-b)*ey,f['z']
  # Common full-block thresholds, 95% kernel mask and 20 m spacing as in the primary analysis.
  # Anchor the grid precisely at (0,0).
  locations=np.array([(u,v) for u in 210*np.arange(-70,71) for v in 210*np.arange(-29,30) if X.min()+300<u<X.max()-300 and Y.min()+300<v<Y.max()-300],dtype=float)
  heights=np.array([np.ptp(h[np.hypot(lx-u,ly-v)<=300]) for u,v in locations])
  assert np.isfinite(heights).all() and np.sum((locations==0).all(axis=1))==1
  for th in (3.,4.,5.):
   p,d,_,s=scores(z,z>0,X,Y,th)
   for (u,v),ht in zip(locations,heights):
    dist=np.linalg.norm(d-[u,v],axis=1)
    rows.append(dict(block=name,threshold=th,east=u,north=v,relief=round(ht,1),dark100=int((dist<=100).sum()),dark250=int((dist<=250).sum())))
   t=[q for q in rows if q['block']==name and q['threshold']==th]
   ref=next(q for q in t if not q['east'] and not q['north'])
   for cap in [10 if name=='FE0086' else 45,1e5]:
    ctr=[q for q in t if q['relief']<=cap and q!=ref]
    print(name,th,'cap',cap,'ref',ref['dark100'],ref['dark250'],'controls',len(ctr),'ge100/250',sum(c['dark100']>=ref['dark100'] for c in ctr),sum(c['dark250']>=ref['dark250'] for c in ctr))
 save('regional',rows)
if __name__=='__main__':run()
