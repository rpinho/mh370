import csv,gzip
from native import *
from scipy.interpolate import RegularGridInterpolator as RGI
sat=Path('../../flapwindobs/raw')
lat=np.arange(-51.875,-30,.25);lon=np.arange(10.125,125,.25)
X,Y=np.meshgrid(lon,lat)
def modelgrid():
 parts=[]
 for k in ['uwnd','vwnd']:
  f,t=source(k)
  yy,xx=f['lat'][:][::-1].astype('f8'),f['lon'][:].astype('f8')
  i=np.flatnonzero(t==np.datetime64('2014-05-01T00'))[0]
  # Apr 30 00 to June 2 00 inclusive
  parts.append(f[k][i-4:i+129][:,::-1].astype('f8'))
  f.close()
 z=parts[0]+1j*parts[1]
 grids=[]
 for step in [1,2]:
  grids.append((np.arange(-24,769,6*step),yy,xx,z[::step]))
 a=stored()
 grids.append(((a['wndt'][110:177]-54)*24,a['wndy'],a['wndx'],(a['uwnd'][110:177]+1j*a['vwnd'][110:177])*.1))
 return grids
def evalgrid(grid,t,y,x):
 ts,ys,xs,z=grid
 it=(t-ts[0])/(ts[1]-ts[0]);it=it.clip(0,len(ts)-1)
 i=np.minimum(it.astype(int),len(ts)-2);ft=it-i
 j=(np.searchsorted(ys,y)-1).clip(0,len(ys)-2)
 k=(np.searchsorted(xs,x)-1).clip(0,len(xs)-2)
 fy=(y-ys[j])/(ys[j+1]-ys[j]);fx=(x-xs[k])/(xs[k+1]-xs[k])
 def interp(i):
  return (1-fx)*((1-fy)*z[i,j,k]+fy*z[i,j+1,k])+fx*((1-fy)*z[i,j,k+1]+fy*z[i,j+1,k+1])
 return np.where((t<ts[0])|(t>ts[-1])|(x<xs[0])|(x>xs[-1])|(y<ys[0])|(y>ys[-1]),np.nan+1j*np.nan,(1-ft)*interp(i)+ft*interp(i+1))
def controls(grids):
 rng=np.random.default_rng(3614)
 n=20000
 t,x,y=rng.uniform(0,744,n),rng.uniform(10,125,n),rng.uniform(-52,-30,n)
 for g in grids:
  reference=RGI(g[:3],g[3],bounds_error=False,fill_value=np.nan)(np.column_stack((t,y,x)))
  assert np.allclose(reference,evalgrid(g,t,y,x),equal_nan=True,atol=1e-10,rtol=1e-10)
 ts,ys,xs,_=grids[0]
 def field(h,y,x):return (h+1j*y)*(x+1)/100
 s=field(ts[:,None,None],ys[None,:,None],xs)
 o=evalgrid((ts,ys,xs,s),t,y,x)
 assert np.allclose(o,field(t,y,x))
 assert np.median(abs(o-field(rng.permutation(t),y,x)))>20
def satellite():
 dd=[]
 for day in range(1,32):
  prefix='201405'+str(day).zfill(2);parts=[]
  for p in ('','B'):
   z=np.frombuffer(gzip.decompress((sat/(p+prefix+'.gz')).read_bytes()),'u1').reshape(2,5,720,1440)[:,:,152:240,40:500].copy()
   parts.append(z)
  dd.append(np.concatenate(parts))
 allobs=np.stack(dd)
 h,s,d,r,q=np.moveaxis(allobs,2,0)
 valid=(h<=240)&(s<=250)&(d<=240)&(q<=250)&((r==2)|(r==0))
 date,orbit,j,k=np.nonzero(valid)
 ix=date,orbit,j,k
 t=date*24+h[ix]/10
 z=1j*s[ix]*.2*np.exp(-1j*d[ix]*np.pi/120)
 return date,orbit,j,k,t,z,r[ix]==2
def monthly(j,k,date,orbit,valid,measure):
 # Equal obs within each date then equal dates at each cell
 nc=X.size;shape=X.shape
 cell=j*shape[1]+k
 ids=(date*nc+cell)[valid]
 count=np.bincount(ids,minlength=31*nc).reshape(31,nc)
 nd=(count>0).sum(axis=0)
 enough=(nd>=16)
 for b in (count[:10],count[10:20],count[20:]):enough&=((b>0).sum(axis=0)>=4)
 for p in range(2):enough&=(np.bincount(cell[valid&(orbit%2==p)],minlength=nc)>=4)
 def calc(x):
  sums=np.bincount(ids,weights=x[valid],minlength=31*nc).reshape(31,nc)
  return (sums/np.maximum(count,1)).sum(axis=0)/np.maximum(nd,1)
 return [np.where(enough,calc(x.real)+1j*calc(x.imag),np.nan+1j*np.nan).reshape(shape) for x in measure]
def do():
 grids=modelgrid()
 controls(grids)
 date,orbit,j,k,t,z,strict=satellite();x,y=lon[k],lat[j]
 lines=[]
 def summary(label,a,b,valid):
  v=valid&np.isfinite(a)&np.isfinite(b)
  diff=(a-b)[v];d=abs(diff)
  lines.append([label,v.sum(),*[f'{w:.5f}'for w in [diff.real.mean(),diff.imag.mean(),np.median(d),np.percentile(d,90),np.sqrt(np.mean(d**2))]]])
 def at(i,off=0):
  ans=[]
  for h in range(0,len(t),100000):
   sl=slice(h,h+100000)
   ans.append(evalgrid(grids[i],t[sl]+off,y[sl],x[sl]))
  return np.concatenate(ans)
 g6,g12,subset=[at(i)for i in range(3)]
 inside=np.isfinite(subset)
 assert np.max(abs(g12[inside]-subset[inside]))<2e-5
 for lag in [-12,-6,-3,-1,0,1,3,6,12]:
  a=at(0,lag) if lag else g6
  summary('lag hours '+str(lag),a,z,inside&strict)
 for tag,sel in [('full dry',np.ones(len(z),bool)),('stored dry',inside),('stored strict',inside&strict)]:
  for label,a,b in [('6h - ASCAT',g6,z),('12h - ASCAT',g12,z),('12h - 6h',g12,g6)]:summary(tag+' passes '+label,a,b,sel)
  def average(grid):
   ts,ys,xs,values=grid
   mask=(ts>=0)&(ts<744)
   assert mask.sum()in(62,124)
   mean=values[mask].mean(axis=0)
   return RGI((ys,xs),mean)((Y,X))
  obs,s6,s12=monthly(j,k,date,orbit,sel,[z,g6,g12])
  f6,f12=map(average,grids[:2])
  mask=np.isfinite(obs)
  for label,a,b in [('6h sampled - ASCAT',s6,obs),('12h sampled - ASCAT',s12,obs),('12h sampled - 6h sampled',s12,s6),('6h full - ASCAT',f6,obs),('12h full - ASCAT',f12,obs),('12h full - 6h full',f12,f6),('6h full - 6h sampled',f6,s6)]:
   summary(tag+' month '+label,a,b,mask)
  if tag=='stored strict':
   for field in (obs,s6,s12):assert np.array_equal(np.isnan(field.real),np.isnan(field.imag))
   np.savez_compressed('common.npz',lon=lon,lat=lat,observed=obs,full6=f6,full12=f12,sampled6=s6,sampled12=s12)
  # Time detriment by date, equal dates ranked for sensitivity, no iid inference.
  with open(tag.replace(' ','_')+'.csv','w')as f:
   c=csv.writer(f,lineterminator='\n');c.writerow(['day','n','6h_rms','12h_rms','12_minus_6_m2s2'])
   for day in range(31):
    use=sel&(date==day)
    left,right=[np.mean(abs(q[use]-z[use])**2)for q in (g6,g12)]
    c.writerow([day+1,use.sum(),f'{np.sqrt(left):.5f}',f'{np.sqrt(right):.5f}',f'{right-left:.5f}'])
 with open('results.csv','w')as f:
  c=csv.writer(f,lineterminator='\n');c.writerow(['test','count','mean_u','mean_v','median_vector','p90_vector','rms_vector']);c.writerows(lines)
if __name__=='__main__':do()
