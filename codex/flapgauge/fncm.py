from count import *
def measure(server=False):
 name='new_GL_PR_AD_FNCM.nc'
 with h5py.File(Range(name,server),'r')as h:
  print({k:h.attrs.get(k)for k in ['platform_name','institution','platform_code','references','project_name']})
  for n in ['TIME','DEPH','EWCT','NSCT','EWCT_QC']:
   v=h[n];print(n,v.shape,v.chunks,{k:v.attrs.get(k)for k in ['units','long_name','standard_name','flag_values','flag_meanings','_FillValue','scale_factor','add_offset']})
  x=h['LONGITUDE'][:];y=h['LATITUDE'][:];t=h['TIME'][:]
  d={}
  for site,(w,s,e,z)in boxes.items():
   ix=np.where((x>=w)&(x<=e)&(y>=s)&(y<=z)&(t>=a)&(t<b))[0]
   print(site,ix.min(),ix.max(),len(ix),x[ix].min(),x[ix].max(),y[ix].min(),y[ix].max(),origin+dt.timedelta(float(t[ix].min())),origin+dt.timedelta(float(t[ix].max())),flush=True)
   d[site]=ix
  ix=d['control']
  for k in ['TIME_QC','POSITION_QC','DEPH','EWCT','NSCT','DEPH_QC','EWCT_QC','NSCT_QC']:
   A=h[k][ix]
   print(k,A.shape,np.nanmin(A),np.nanmax(A),A[0].flatten()[:8],flush=True)
if __name__=='__main__':measure(True)
