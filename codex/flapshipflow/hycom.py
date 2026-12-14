from test import *
import concurrent.futures
depth,lat,lon,time=[np.fromstring(s,sep=',')for s in list(filter(None,Path('hycom_axes').read_text().splitlines()))[-8:][1::2]]
zero=(dt.datetime(2014,11,1)-dt.datetime(2000,1,1)).total_seconds()/3600
tm=(time-zero)/24
assert depth[14:16].tolist()==[50.,60.] and (np.diff(time)>0).all() and set(np.diff(time)[(tm[:-1]>21)&(tm[:-1]<41)])<={3,6}
j,l=lat.searchsorted([-26,-20]);i,k=lon.searchsorted([47.5,55.9])
first,last=tm.searchsorted([22,41])
def urls():
 for a in range(first,last,25):
  b=min(last,a+25)
  sub=f'[{a}:1:{b-1}][14:1:15][{j}:1:{l}][{i}:1:{k}]'
  yield a,b,'https://tds.hycom.org/thredds/dodsC/GLBv0.08/expt_53.X/data/2014.dods?water_u.water_u'+sub+',water_v.water_v'+sub
def decode(buf,n):
 h,b=buf.split(b'Data:\n',1)
 assert h.index(b'Int16 water_u')<h.index(b'Int16 water_v')
 v=np.frombuffer(b,'>i4').reshape(2,-1)
 assert np.all(v[:,:2]==n*2*(l-j+1)*(k-i+1)) and v.min()>=-32768 and v[:,2:].max()<=32767
 v=v[:,2:].reshape(2,n,2,l-j+1,k-i+1).astype(float)
 v[v==-30000]=np.nan;v*=.001
 assert np.nanmax(abs(v))<5
 return np.moveaxis(v,0,-1)
def download(job):
 a,b,url=job;p=Path('data')/f'h{a}'
 if p.exists():return
 q=p.with_suffix('.part')
 for _ in range(3):
  r=subprocess.run(['curl','-gfsSL','--max-time','75',url,'-o',str(q)])
  if r.returncode:continue
  try:decode(q.read_bytes(),b-a)
  except (AssertionError,ValueError):continue
  q.replace(p);print(a,p.stat().st_size,flush=True);return
 raise IOError(url)
if __name__=='__main__':
 print(tm[first],tm[last-1],lat[j],lat[l],lon[i],lon[k])
 with concurrent.futures.ThreadPoolExecutor(2)as e:list(e.map(download,urls()))
