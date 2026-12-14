import os
from run import *
from pack import parse
from pathlib import Path
import sys,gc,hashlib
# Daily means at noon UTC. Full days in each month, optional sparse selection.
def fields(root,nmonths,dx,dtstep):
 names=list(csv.DictReader(open(os.environ.get('FIELD_TABLE','checked.csv'))))
 groups={}
 for r in names:
  groups[r['file']]=r
 xs=np.arange(921)[::dx]*.1+30
 ys=np.arange(521)[::dx]*.1-48
 months=[f'{2014+(i+2)//12}{(i+2)%12+1:02}'for i in range(nmonths)]
 n=sum(len(np.arange(0,int(float(groups['u'+key]['day1'])-float(groups['u'+key]['day0']))+1,dtstep)) for key in months)
 out=np.empty((n,len(ys),len(xs),2),np.float32)
 times=[];offset=0
 for key in months:
  for c0,v in enumerate('uv'):
   s=v+key;buf=(root/s).read_bytes()
   assert hashlib.sha256(buf).hexdigest()==groups[s]['sha256']
   t,a,y,x=parse(s,buf)
   a=a[::dtstep,::dx,::dx]
   target=out[offset:offset+len(a),:,:,c0];target[:]=a;target[a==-32768]=np.nan;target*=.0003051851
  times.extend(t[::dtstep]);offset+=len(a)
 assert offset==n
 return Grid(xs,ys,np.array(times),out)
def run(root,nmonths):
 base,wind=load('ocean.npz');w,_=stokes()
 pinned=np.load('pinned.npy')
 out=np.full((40,2,3,4,2,11,4),np.nan)
 for si,(dx,dtstep)in enumerate([(4,3),(4,1),(1,3),(1,1)]):
  ocean=fields(root,nmonths,dx,dtstep)
  if si==0:
   assert np.array_equal(ocean.tx,base.tx[:ocean.nt])
   assert np.array_equal(base.values[:ocean.nt],ocean.values,equal_nan=True)
  for date in sorted(set(x['day'] for x in items)):
   idx=[i for i,x in enumerate(items)if x['day']==date]
   xy=np.array([start(items[i])for i in idx]).reshape(-1,2)
   t=(dt.date.fromisoformat(date)-dt.date(2014,3,8)).days
   for d,days in enumerate([30,90]):
    if t+days>ocean.tx[-1]:continue
    for m in range(3):
     for j,k in enumerate([32,64]):
      value=rk((ocean,wind),w,m,xy,t,days,1/k)
      out[idx,d,m,si,j]=value.reshape(-1,11,4)
    if si==0:
     expect=pinned[idx,d,:,-2:];actual=out[idx,d,:,si]
     assert np.array_equal(expect[...,3],actual[...,3])
     print('ref diff',abs(actual-expect).max())
     assert abs(actual-expect).max()<.00005
    print(si,date,days,len(idx),flush=True)
  del ocean;gc.collect()
 if nmonths==16:assert np.isfinite(out).all()
 np.save(f'forcing{nmonths}.npy',out)
if __name__=='__main__':run(Path(sys.argv[1]),int(sys.argv[2]))
