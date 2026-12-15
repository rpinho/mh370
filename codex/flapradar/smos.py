import tarfile,io,h5py
from prepare import *
def read(p):
 with tarfile.open(p,mode='r:gz') as q:
  f,=[x for x in q.getmembers() if x.name.endswith('.nc')]
  buf=q.extractfile(f).read()
 if buf.startswith(b'CDF'):
  from scipy.io import netcdf_file
  return netcdf_file(io.BytesIO(buf),mmap=False)
 return h5py.File(io.BytesIO(buf))
from sample import track,g,model
import csv
def load():
 rows=[]
 for file in sorted(raw.glob('daily???')):
  with read(file) as f:
   V=f.variables; xx,yy=np.meshgrid(V['lon'][:],V['lat'][:])
   def field(k):
    d=V[k]
    return np.where(d[:]==d._FillValue,np.nan,d[:].astype(float)*getattr(d,'scale_factor',1)+getattr(d,'add_offset',0))
   s='Sea_Surface_Salinity';a=field(s);r=field(s+'_Rain_Corrected');u=field(s+'_Error');q=field(s+'_QC')
   assert V[s+'_QC'].flag_meanings==b'good_quality dubious_quality' and V[s].add_offset==30 
   assert V['Mean_Acq_Time'].units==b'days since 2000-01-01T00:00:00Z'
   h=(field('Mean_Acq_Time')-(dt.date(2014,3,8)-dt.date(2000,1,1)).days)*24
   box=(xx>89)&(xx<95)&(yy>-38)&(yy<-32)
   valid=box&(h>=0)&(h<168)&(q==0)&(a>20)&(a<=42)&(r>20)&(r<=42)&(u>0)&(u<5)
   print(file.name,'box, good in box, near',int((box&np.isfinite(a)).sum()),valid.sum(),end=' ')
   k=0;last=-999;count=0
   for ij in sorted(zip(*np.where(valid)),key=lambda z:h[z]):
    t=h[ij];x=float(xx[ij]);y=float(yy[ij])
    loc=[track[0,1:3]]+[tuple(np.interp(t,track[:,0],track[:,j]) for j in (i,i+1)) for i in (1,3)]
    dist=[g.inv(x,y,*point)[2]/1000 for point in loc]
    if min(dist)>200:continue
    if t-last>.5:k+=1
    last=t;count+=1
    rows.append(dict(k=file.name[-3:]+str(k),h=t,x=x,y=y,FD=dist[0],H=dist[1],B=dist[2],obs=a[ij],cap=r[ij],sig=u[ij]))
   print(count)
 return rows
if __name__=='__main__':
 data=load()
 for k in 'hb':
  for w in (0,50,75):
   for v,x in zip(data,model(k,data,w,11 if w else 1)):v[k+str(w)]=x
 with open('smos.csv','w') as f:
  w=csv.DictWriter(f,list(data[0]),lineterminator='\n');w.writeheader();w.writerows(data)
