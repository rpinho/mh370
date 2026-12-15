import hashlib,sys,subprocess
from pathlib import Path
import numpy as np
from grid import *
url='https://tds.hycom.org/thredds/dodsC/GLBv0.08/expt_53.X/data/2014'
def pull(query,f):
 if not f.exists():
  tmp=f.with_suffix('.partial')
  subprocess.run(['curl','--http1.1','-gfsSL','--max-time','150','--max-filesize','20000000',url+query,'-o',str(tmp)],check=True)
  tmp.rename(f)
 print(f,hashlib.sha256(f.read_bytes()).hexdigest(),f.stat().st_size,flush=True)
 return f.read_bytes()
def get(start,end):
 # 87.04E..101.04E; 40S..30S.
 sub=f'[{start}:1:{end}][0:1:0][1000:1:1125][3338:1:3513]'
 q='.dods?water_u.water_u'+sub+',water_v.water_v'+sub
 data=pull(q,Path(f'uv{start}-{end}.dods'))
 h,b=data.split(b'Data:\n')
 dims=(end-start+1,126,176);n=np.prod(dims)
 assert len(b)==(n+2)*8,(h,len(b),n)
 arr=np.frombuffer(b,dtype='>i4').reshape(2,-1)
 assert (arr[:,:2]==n).all()
 uv=arr[:,2:].reshape((2,*dims))
 assert abs(uv).max()<4000
 print(np.min(uv),np.max(uv),flush=True)
 return uv.astype('int16')
if __name__=='__main__':
 stop=520 if 'one' in sys.argv else 645
 out=[]
 for a in range(519,stop,12):
  out.append(get(a,min(stop,a+12)-1))
 if stop==645:
  np.savez_compressed('velocity.npz',uv=np.concatenate(out,axis=1),t=time[519:645]-hours(8),x=lon[3338:3514],y=lat[1000:1126])
