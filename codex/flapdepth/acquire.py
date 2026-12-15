from pathlib import Path
import csv, numpy as np,hashlib,concurrent.futures,subprocess,time
raw=Path('../raw')
rows=lambda n:list(csv.DictReader(open(n+'.csv')))
data=[r for r in rows('cohort')if r['state']=='attached']
d,y,x,t=[np.fromstring(s,sep=',') for s in list(filter(None,Path('hycom_axes').read_text().splitlines()))[-8:][1::2]]
t=t[519:640]-t[519];assert d[7]==15 and t[-1]==366 and set(np.diff(t))=={3,6}
url='https://tds.hycom.org/thredds/dodsC/GLBv0.08/expt_53.X/data/2014.dods?'
def tile(r,w=60):
 i=np.searchsorted(x,float(r['start_lon']));j=np.searchsorted(y,float(r['start_lat']))
 return j-w,i-w,2*w+1
def decode(b,n,N):
 h,a=b.split(b'Data:\n',1)
 assert h.index(b'Int16 water_u')<h.index(b'Int16 water_v')
 u=np.frombuffer(a,'>i4').reshape(2,-1)
 assert np.all(u[:,:2]==n*N*N) and u.min()>=-32768 and u[:,2:].max()<=32767
 return u[:,2:].reshape(2,n,N,N).astype('int16')
def get(r):
 j,i,N=tile(r);out=[]
 for k,l in [(519,578),(579,639)]:
  sub=f'[{k}:1:{l}][7:1:7][{j}:1:{j+N-1}][{i}:1:{i+N-1}]'
  link=url+'water_u.water_u'+sub+',water_v.water_v'+sub
  p=raw/(r['id']+'_'+str(k)+'.dods')
  for a in range(4):
   if not p.exists():
    tmp=p.with_suffix('.part')
    s=subprocess.run(['curl','--globoff','-fsSL','--max-time','150',link,'-o',str(tmp)])
    if s.returncode:time.sleep(1+a*3);continue
    try:decode(tmp.read_bytes(),l-k+1,N)
    except (ValueError,AssertionError):time.sleep(2+a);continue
    tmp.replace(p)
   b=p.read_bytes();decode(b,l-k+1,N)
   out.append([p.name,len(b),hashlib.sha256(b).hexdigest(),link]);print(p.name,len(b),flush=True);break
  else:raise IOError(link)
 return out
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(2)as pool:
  parts=list(pool.map(get,data))
 with open('tiles.csv','w')as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(['file','size','sha256','link'])
  for pair in parts:w.writerows(pair)
