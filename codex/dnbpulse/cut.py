import h5py,hashlib,json,csv
from pathlib import Path
import numpy as np
from scipy.ndimage import maximum_filter,minimum_filter
from pyproj import Geod
geo=Geod(ellps='WGS84')
lut=np.fromfile('lut.bin','<i4')
assert len(lut)==4064 and lut.max()==32 and lut.min()==1 and np.all(lut==lut[::-1])
dy,dx=np.mgrid[-5:6,-5:6];ring=np.maximum(abs(dx),abs(dy))>=3
def chips(a,i,j):
 return a[i[:,None,None]+dy,j[:,None,None]+dx]
def prep(day,x,r,q,g,meta,ham,check,rng):
 mask=(x>=0)&(x<=4095)&(q==0)&(g['quality_flag'][:]==0)&np.isin(g['land_water_mask'][:],[0,6,7])
 mask=minimum_filter(mask,size=11,mode='constant',cval=0)
 moon=g['lunar_zenith'][:];mask&=(moon>10000)&(moon<18001)&check.repeat(16)[:,None]
 # prefilter maximum, peak at least 15 above 11x11 minimum (necessary). Chunk exact ring checks.
 can=(x==maximum_filter(x,size=5))&mask&(x.astype(np.int32)-minimum_filter(x,size=11)>=15)
 i,j=np.where(can)
 keep=[]
 for base in range(0,len(i),10000):
  z=chips(x,i[base:base+10000],j[base:base+10000]);bg=np.median(z[:,ring],axis=1)
  keep.append(z[:,5,5]-bg>=15)
 k=np.concatenate(keep);i,j=i[k],j[k]
 lat=g['latitude'][:];lon=g['longitude'][:]
 # Reference source, separate from primary selection
 def near(x0,y0):
  ii,jj=np.where((abs(lon-x0)<.03)&(abs(lat-y0)<.03))
  d=geo.inv(lon[ii,jj],lat[ii,jj],np.full(len(ii),x0),np.full(len(ii),y0))[2]
  n=np.argmin(d)
  return ii[n],jj[n]
 ia,ja=near(97.8367,5.7412)
 groups=[('anchor',np.array([ia]),np.array([ja]))]
 if day==66:
  it,jt=near(94.1292,5.3686)
  assert (it,jt)==(873,1310)and x[it,jt]==383
  groups.append(('target',np.array([it]),np.array([jt])))
 # Draw random usable windows on water. Mask includes no threshold on center or flanks.
 local=mask[9::16]&((ham==0)[:,None])&(abs(np.arange(4064)-1310)<250)
 ir,jr=np.where(local);sel=rng.choice(len(ir),min(1000,len(ir)),replace=False)
 groups.append(('random',ir[sel]*16+9,jr[sel]))
 groups.append(('peaks',i,j))
 # Empirical response along the frame for each mirror computed over other nearby rows of time series.
 # Single detector line offset at each column relative to a 31-column local median
 xx=x.reshape(-1,16,4064)
 from scipy.ndimage import median_filter
 pattern=[]
 for h in [0,1]:
  v=xx[(ham==h)&check].astype(float)
  v[(v<0)|(v>4095)]=np.nan
  pattern.append(np.nanmedian(v,axis=0))
 pat=np.array(pattern)
 cor=pat-median_filter(pat,size=(1,1,31),mode='nearest')
 print(day,'peak candidates',len(i),'pool',len(ir),'anchor',ia,ja,'mode',lut[ja],flush=True)
 out=[]
 for name,u,v in groups:
  if name=='peaks' and day==66:
   ok=(abs(u-873)>10)|(abs(v-1310)>10)
   u,v=u[ok],v[ok]
  index=np.column_stack((u*0+day,u,v,ham[u//16],lut[v],moon[u,v],mask[u,v],lon[u,v],lat[u,v],g['sensor_zenith'][:][u,v]))
  out.append((np.full(len(u),name),index,chips(x,u,v),chips(r,u,v),chips(cor[ham].reshape(x.shape),u,v).astype('f4')))
 return out
def load():
 outputs=[];rng=np.random.default_rng(6060);hashes=[]
 for name,_,url in json.load(open('ocean.json')):
  p=Path('../../dnbalt/raw')/url.split('/')[-1];b=Path('../../dnb1855/raw')/name
  g,=b.parent.glob(name[:5].replace('02','03')+name[5:22]+'*.nc')
  for path in (p,b,g):
   with path.open('rb') as f:hashes.append(hashlib.file_digest(f,'sha256').hexdigest()+'  '+str(path))
  with h5py.File(p)as a,h5py.File(b)as c,h5py.File(g)as f:
   day=int(name.split('.')[1][5:])
   sa=a['scan_line_attributes'];sc=c['scan_line_attributes'];sg=f['scan_line_attributes']
   n=len(sc['scan_start_time']);ham=sa['HAM_side'][:n];s=sc['scan_start_time'][:]
   assert np.array_equal(sa['scan_start_time'][:n],s) and np.array_equal(ham,sg['HAM_side'][:]) and np.array_equal(ham,sc['scan_state_flags'][:]&1)
   x=a['earth_view_data/EV_DNB_HGS'][:n][:,::-1].reshape(-1,4064)
   r=c['observation_data/DNB_observations'][:];q=c['observation_data/DNB_quality_flags'][:]
   check=(sc['scan_quality_flags'][:]==0)&(sg['scan_quality'][:]==0)
   assert x.shape==r.shape
   outputs.extend(prep(day,x,r,q,f['geolocation_data'],sa,ham,check,rng))
   del x,r,q
 np.savez_compressed('panels.npz',**{k:np.concatenate(v)for k,v in zip(('name','meta','x','r','corr'),zip(*outputs))})
 Path('RAW').write_text('\n'.join(hashes)+'\n')
if __name__=='__main__':load()
