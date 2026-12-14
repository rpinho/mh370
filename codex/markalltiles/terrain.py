from tile import *
def run():
 d=rio.open('../../records/grid.tif')
 assert d.crs.to_epsg()==3857
 T=pyproj.Transformer.from_crs(4326,3857,always_xy=True)
 def sample(x,y):
  e,n=T.transform(x,y)
  ix=np.floor((e-d.transform.c)/150).astype(int)
  iy=np.floor((d.transform.f-n)/150).astype(int)
  assert np.all((ix>0)&(ix<d.width-1)&(iy>0)&(iy<d.height-1))
  b=(iy//512)*60+ix//512
  order=np.argsort(b,kind='stable')
  blocks=b[order];edges=np.r_[0,np.flatnonzero(np.diff(blocks))+1,len(order)]
  z=np.empty((len(ix),5))
  for a,h in zip(edges[:-1],edges[1:]):
   p=order[a:h];j,k=ix[p],iy[p];x0,y0=j.min()-1,k.min()-1
   m=d.read(1,window=rio.windows.Window(x0,y0,j.max()-x0+2,k.max()-y0+2))
   j-=x0;k-=y0
   z[p]=np.column_stack([m[k,j],m[k,j-1],m[k,j+1],m[k-1,j],m[k+1,j]])
  v=(z>-10000)&(z<0)
  ok=v.all(1)
  slope=np.full(len(x),np.nan)
  slope[ok]=np.degrees(np.arctan(np.hypot(z[ok,2]-z[ok,1],z[ok,4]-z[ok,3])/(300*np.cos(np.deg2rad(y[ok])))))
  return slope,z[:,0]
 rng=np.random.default_rng(53503)
 xs,ys=rng.uniform([88,-38],[96,-32],(4096,2)).T
 truth=np.ravel(list(d.sample(zip(*T.transform(xs,ys)))))
 assert np.array_equal(sample(xs,ys)[1],truth)
 valid=truth>-10000
 assert sum(valid)>300 and np.mean(truth[valid]==np.roll(truth[valid],1))<.01
 print('raster controls',sum(valid),flush=True)
 t=(np.arange(10)+.5)*.2
 i,j=np.meshgrid(t-1,t-1)
 si,di=np.meshgrid(u.S_CENTERS,u.D_CENTERS,indexing='ij')
 pieces=[]
 s.prepare(box);s.prepare(strip)
 for a in range(0,430,43):
  ss=(si[a:a+43].ravel()[:,None]+i.ravel()).ravel()
  dd=(di[a:a+43].ravel()[:,None]+j.ravel()).ravel()
  y,x=arc.sd_to_latlon(ss,dd)
  slope,z=sample(x,y)
  vis=np.zeros(len(x),bool)
  for r in ras:
   v=scan(r,x,y)
   vis|=(v>0)&(v!=256)
  near=u.query_armada_cleared(y,x,tree)
  p=s.contains_xy(strip,x,y);orig=s.contains_xy(box,x,y)
  print(a,'valid slope, older image but no slope',np.isfinite(slope).sum(),sum(vis & ~np.isfinite(slope)),flush=True)
  pieces.append(np.stack([slope,vis,p,orig,near],axis=0).astype('float32'))
 np.save('terrain.npy',np.hstack(pieces).reshape(5,*shp,100))
if __name__=='__main__':run()
