import h5py,datetime as dt,json,hashlib,numpy as np
from pathlib import Path
def pair(early=False):
 raw=Path('../raw')
 f=h5py.File(raw/('SNPP_VIIRS.20140424T184200.L1A.nc' if early else 'SNPP_VIIRS.20140424T185400.L1A.nc'))
 s=f['scan_line_attributes/scan_start_time'][:]
 off=(dt.date(1993,1,1)-dt.date(1958,1,1)).days*86400+27
 a=f["earth_view_data/EV_DNB_HGS"][:,:,1260:1361]
 print('valid hgs scans',len(s),np.where(np.any(a<0,axis=(1,2)))[0])
 r=np.zeros_like(a,dtype='f4');q=np.zeros_like(a,dtype='u1');h=np.full(len(s),-1)
 z=f['scan_line_attributes/HAM_side'][:]
 av=[]
 good=(z<2)
 assert good.sum()>=202 and np.all(a[~good]==-999) and np.all(s[~good]<0)
 a,s,z,r,q,h=[v[good] for v in (a,s,z,r,q,h)]
 for item in json.load(open('earlysdr.json' if early else 'sdrfiles.json')):
  p=raw/item['file'];assert hashlib.sha256(p.read_bytes()).hexdigest()==item['sha256']
  b=h5py.File(p);x=b['All_Data/VIIRS-DNB-SDR_All']
  for j in range(4):
   att=b['Data_Products/VIIRS-DNB-SDR/VIIRS-DNB-SDR_Gran_'+str(j)].attrs
   st=att['N_Beginning_Time_IET'][0,0]*1e-6-off
   en=att['N_Ending_Time_IET'][0,0]*1e-6-off
   n=int(att['N_Number_Of_Scans'][0,0]);assert n==x['NumberOfScans'][j]
   if en<s[0] or st>s[-1]:continue
   u=np.where((s>=st-.001)&(s<en))[0]
   k=round((s[u[0]]-st)/1.77927)
   v=np.arange(k,k+len(u))
   assert v[-1]<n
   start=st+(en-st-.55)*v/(n-1)
   print(j,n,'start-index',u[0],k,'end-index',u[-1],v[-1],'max time error s',round(abs(start-s[u]).max(),6))
   assert abs(start-s[u]).max()<.003
   av.extend(list(start-s[u]))
   sl=slice(j*48*16,(j+1)*48*16)
   for key,out in [('Radiance',r),('QF1_VIIRSDNBSDR',q)]:
    out[u]=x[key][sl,1260:1361].reshape(48,16,-1)[v]
   assert (h[u]==-1).all()
   h[u]=x['QF2_SCAN_SDR'][:][j*48+v]
 print('HAM',np.unique(np.c_[h,z],axis=0,return_counts=True),'flags',np.unique(q,return_counts=True),'rad range',r.min(),r.max())
 assert (h>=0).all() and ((h&1)==z).all()
 np.savez_compressed('early.npz' if early else 'apr.npz',x=a,r=r,h=h,q=q,errors=av,s=s)
if __name__=='__main__':pair();pair(True)
