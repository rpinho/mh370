from survey import root,g,arc,np,csv,json
from scipy.ndimage import binary_erosion
def inside(polys,x,y):
 result=np.zeros(x.shape,bool)
 for poly in polys:
  picked=np.zeros(x.shape,bool)
  for ring in poly:
   a,b=np.asarray(ring).T
   if a.min()>x.max() or a.max()<x.min() or b.min()>y.max() or b.max()<y.min():continue
   active=np.flatnonzero((x>a.min())&(x<a.max())&(y>b.min())&(y<b.max()))
   for j in active:
    ix=np.flatnonzero((b[1:]>y[j])!=(b[:-1]>y[j]))
    loc=a[ix]+(a[ix+1]-a[ix])*(y[j]-b[ix])/(b[ix+1]-b[ix])
    picked[j]^=int((loc>x[j]).sum())%2==1
  result|=picked
 return result
def lab():
 rng=np.random.default_rng(4982);x,y=rng.uniform(-1.5,1.5,(2,4096))
 a=[[-1,0],[0,-1],[1,0],[0,1],[-1,0]]
 b=np.array(a)*.4
 c=np.array(a)*.2+1
 d=abs(x)+abs(y)
 mask=((d<1)&(d>.4))|(abs(x-1)+abs(y-1)<.2)
 test=[[a,b],[c]]
 assert np.array_equal(inside(test,x,y),mask)
 assert (inside(test,x[rng.permutation(len(x))],y)!=mask).sum()>850
 print('4096 independent polygon controls passed')
def verify():
 rows=list(csv.DictReader(open('centres.csv')))
 x,y=np.array([(float(r['lon']),float(r['lat']))for r in rows]).T
 poly=json.load(open(root/'seabed/dt.geojson'))['features'][0]['geometry']['coordinates']
 hit=inside(poly,x,y)
 assert np.array_equal(hit,[int(r['dt_vector'])for r in rows])
 n=sum(r['window']=='core'for r in rows)
 print('raw WFS',hit[:n].sum(),hit[n:].sum())
 z=np.load('native.npz');left,top,dx,dy=z['ref']
 assert np.array_equal(np.floor(np.stack([(x[:n]-left)/dx,(top-y[:n])/dy],axis=-1)),z['xy'])
 # Bound the nearest empty Deep Tow overview pixel by exhaustive search of exposed blank pixel centres.
 a=np.load('display.npz')
 lx,ty,sx,sy,nx,ny=a['ref1']
 x0=int((x[:n].min()-lx-.95)/sx);x1=int((x[:n].max()-lx+.95)/sx)
 y0=int((ty-y[:n].max()-.80)/sy);y1=int((ty-y[:n].min()+.80)/sy)
 dt=np.unpackbits(a['mask1'][y0:y1],axis=-1)[:,x0:x1].astype(bool)
 blank=~dt
 i,j=np.where(blank&~binary_erosion(blank,border_value=1))
 lon=lx+(x0+j+.5)*sx;lat=ty-(y0+i+.5)*sy
 result=[]
 for k,r in enumerate(rows[:n]):
  d=g.inv(np.full(len(i),x[k]),np.full(len(i),y[k]),lon,lat)[2];j=d.argmin()
  assert d[j]<75e3
  p=z['pixels'][k]
  result.append(dict(lat=y[k],lon=x[k],centre=int(p[50,50]),pixels=p.size,blank=int(np.isin(p,[0,256]).sum()),levels=len(np.unique(p)),minimum=int(p.min()),maximum=int(p.max()),first_empty_DT_km=d[j]/1000,empty_lon=lon[j],empty_lat=lat[j]))
 arc.out('checks',result)
 for k in ('blank','levels','first_empty_DT_km'):print(k,min(r[k]for r in result),max(r[k]for r in result))
if __name__=='__main__':lab();verify()
