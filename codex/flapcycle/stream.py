from pathlib import Path
import numpy as np,datetime as dt,subprocess,hashlib,csv
origin=dt.datetime(2015,6,1)
base='https://tds.hycom.org/thredds/dodsC/GLBv0.08/expt_53.X/data/2015'
def fetch(n,url):
 p=Path('data',n)
 if not p.exists():
  subprocess.run(['curl','-gfsSL','--retry','2','--max-time','55',url,'-o',str(p)+'.part'],check=True)
  q=Path(str(p)+'.part')
  assert (b'Data:\n' in q.read_bytes() if '.dods?'in url else q.stat().st_size>1000)
  q.rename(p)
 return (n,url,hashlib.sha256(p.read_bytes()).hexdigest())
def axes():
 lines=list(filter(None,Path('data/axes').read_text().splitlines()))
 dep,y,x,t=[np.fromstring(v,sep=',') for v in lines[-7::2]]
 t=t/24-(origin-dt.datetime(2000,1,1)).days
 assert dep[0]==0 and np.all(np.diff(t)>0)
 a,b=t.searchsorted([8,61]);c,d=y.searchsorted([-22.4,-20.8]);e,f=x.searchsorted([54.4,57])
 assert set(np.diff(t[a:b]))<={.125,.25}
 return dep,y,x,t,a,b,c,d,e,f
def make():
 rows=[fetch('axes',base+'.ascii?depth,lat,lon,time'),fetch('meta',base+'.das')]
 dep,y,x,t,a,b,c,d,e,f=axes()
 print(dep[:5],a,b,c,d,e,f,t[a],t[b-1],flush=True)
 for i in range(a,b,80):
  j=min(b,i+80)
  sub=f'[{i}:1:{j-1}][0:1:2][{c}:1:{d}][{e}:1:{f}]'
  rows.append(fetch('hy'+str(i),base+'.dods?water_u.water_u'+sub+',water_v.water_v'+sub))
 with open('urls.csv','w')as h:
  w=csv.writer(h,lineterminator='\n');w.writerow(['name','url','sha256']);w.writerows(rows)
if __name__=='__main__':make()
