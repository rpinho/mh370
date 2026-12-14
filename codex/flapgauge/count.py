from remote import *
import numpy as np,datetime as dt
origin=dt.datetime(1950,1,1)
boxes={'local':(54.5,-22.5,58.5,-19),'control':(48,-26,62,-16)}
a=(dt.datetime(2014,3,1)-origin).days
b=(dt.datetime(2015,8,1)-origin).days
def sample(name,path):
 out=[]
 with h5py.File(path,'r')as h:
  assert h['TIME'].attrs['units'].startswith(b'days since 1950-01-01')
  t=h['TIME'][:];x=np.broadcast_to(h['LONGITUDE'][()],t.shape);y=np.broadcast_to(h['LATITUDE'][()],t.shape)
  for region,(w,s,e,z)in boxes.items():
   p=(x>=w)&(x<=e)&(y>=s)&(y<=z)
   g=p&(t>=a)&(t<b)
   def fmt(t):return str((origin+dt.timedelta(days=float(t))).replace(microsecond=0))
   row=dict(file=name,region=region,source=str(h.attrs.get('source',b'')).strip("b'"),records=len(t),region_n=p.sum(),first=fmt(t[p].min())if p.any()else'',last=fmt(t[p].max())if p.any()else'',window_n=g.sum(),params=' '.join(k for k in ['EWCT','NSCT','HCSP','HCDT','SLEV']if k in h))
   print(row)
   out.append(row)
 return out
def run():
 A=[]
 for p in sorted(Path('raw').glob('*.nc')):A+=sample(p.name,p)
 for k in u:
  if 'AD_'in k:A+=sample(k,Range(k))
 with open('samples.csv','w')as f:
  w=csv.DictWriter(f,fieldnames=A[0],lineterminator='\n');w.writeheader();w.writerows(A)
if __name__=='__main__':run()
