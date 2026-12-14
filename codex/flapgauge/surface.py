from audit import *
from pyproj import Geod
def extract(server=False):
 name='new_GL_PR_AD_FNCM.nc'
 with h5py.File(Range(name,server),'r')as h:
  t=h['TIME'][:];x=h['LONGITUDE'][:];y=h['LATITUDE'][:]
  w,s,e,z=boxes['control'];ix=np.where((x>=w)&(x<=e)&(y>=s)&(y<=z)&(t>=a)&(t<b))[0]
  assert np.all(np.diff(ix)==1)
  start,stop=ix[0],ix[-1]+1
  A={k:h[k][start:stop,0]for k in ['DEPH','EWCT','NSCT','DEPH_QC','EWCT_QC','NSCT_QC']}
  assert h['EWCT'].attrs['units']==b'm s-1'and h['NSCT'].attrs['units']==b'm s-1'
  assert h['EWCT'].attrs['standard_name']==b'eastward_sea_water_velocity'and h['NSCT'].attrs['standard_name']==b'northward_sea_water_velocity'
  assert np.all(h['TIME_QC'][start:stop]==1) and np.all(h['POSITION_QC'][start:stop]==1)
  print([(k,np.min(v),np.max(v)) for k,v in A.items()])
  out=[];r=Geod(ellps='WGS84').inv(x[ix],y[ix],np.full(len(ix),55.53),np.full(len(ix),-21.12))[2]/1000
  for j,n in enumerate(ix):
   w,s,e,z=boxes['local']
   loc=w<=x[n]<=e and s<=y[n]<=z
   east,north,d=[float(A[k][j]) for k in ['EWCT','NSCT','DEPH']]
   vq,uq,dq=[int(A[k][j])for k in ['NSCT_QC','EWCT_QC','DEPH_QC']]
   good=max(abs(east),abs(north),abs(d))<1.e10 and vq==uq==dq==1
   def fmt(v):return round(v,7) if abs(v)<1e10 else ''
   out.append(dict(idx=n,local=int(loc),time=(origin+dt.timedelta(days=float(t[n]))).isoformat()+'Z',longitude=x[n],latitude=y[n],km_center=round(r[j],4),depth_m=fmt(d),ew_ms=fmt(east),ns_ms=fmt(north),ew_qc=uq,ns_qc=vq,depth_qc=dq,good=int(good)))
  save('fncm_firstbin',out)
  for local in [False,True]:
   sel=[v for v in out if v['local']or not local]
   print(local,len(sel),Counter((v['depth_qc'],v['ew_qc'],v['ns_qc'])for v in sel),Counter(v['depth_m']for v in sel).most_common(10))
   good=[v for v in sel if v['good']]
   if good:print(good[0],good[-1])
if __name__=='__main__':extract()
