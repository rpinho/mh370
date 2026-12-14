from grid import *
import hashlib,subprocess,csv,concurrent.futures,time as clock
base='https://tds.hycom.org/thredds/dodsC/GLBv0.08/expt_53.X/data/2014.dods?'
dest=Path('../hy')
def get(segment):
 i,j=segment
 sub=f'[{i}:1:{j}][0:1:2][1025:1:1100][3363:1:3450]'
 url=base+'water_u.water_u'+sub+',water_v.water_v'+sub;f=dest/f'{i}-{j}.dods'
 for k in range(3):
  if not f.exists():
   a=subprocess.run(['curl','-gfSsL','--max-time','100',url,'-o',str(f)+'.part'])
   if a.returncode:clock.sleep(4);continue
   Path(str(f)+'.part').replace(f)
  raw=f.read_bytes()
  try:
   h,b=raw.split(b'Data:\n');n=(j-i+1)*3*76*88
   assert len(b)==8*(n+2)
   both=np.frombuffer(b,dtype='>i4').reshape(2,-1)
   assert (both[:,:2]==n).all() and np.max(abs(both[:,2:]))<4000
   print(i,j,len(raw),flush=True)
   return [i,j,url,hashlib.sha256(raw).hexdigest()],both[:,2:].reshape(2,-1,3,76,88).astype('int16')
  except (AssertionError,ValueError):
   f.rename(f.with_suffix('.bad'+str(k)))
 raise ValueError(segment)
if __name__=='__main__':
 dest.mkdir(exist_ok=True)
 assert np.array_equal(depth[:3],[0,2,4])
 start,stop=511,653
 with concurrent.futures.ThreadPoolExecutor(2)as pool:
  results=list(pool.map(get,[(i,min(i+12,stop)-1)for i in range(start,stop,12)]))
 uv=np.concatenate([r[1]for r in results],axis=1)
 orig=np.load('velocity.npz')
 assert np.array_equal(uv[:,8:134,0],orig['uv'][:,:,25:101,25:113])
 t=time[start:stop]-hours(8)
 assert t[0]<=-23 and t[-1]>=405
 np.savez_compressed('depth.npz',uv=uv,x=lon[3363:3451],y=lat[1025:1101],t=t)
 with open('depth.csv','w')as f:
  w=csv.writer(f);w.writerow(['start','end','source','sha256']);w.writerows([r[0]for r in results])
 print('surface bytes verified',t[0],t[-1],uv[:,8:134,0].size)
