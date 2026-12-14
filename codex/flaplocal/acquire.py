from cohort import *
import subprocess,concurrent.futures,re,time,calendar
raw=Path('../raw');assert raw.is_dir()
def stamp(s):return dt.datetime.fromisoformat(s.rstrip('Z'))
def split(t0,t1):
 while t0<t1:
  d=dt.datetime(t0.year+int(t0.month==12),t0.month%12+1,1)
  yield t0,min(t1,d-dt.timedelta(hours=1))
  t0=d
def get(name,url,valid):
 dest=raw/name
 if not dest.exists():
  for i in range(4):
   tmp=raw/(name+'.cache')
   p=subprocess.run(['curl','-gfsSL','--max-time','180','--connect-timeout','15','--max-filesize','20000000',url,'-o',str(tmp)])
   if p.returncode==0 and valid(tmp.read_bytes()):tmp.replace(dest);break
   time.sleep(3+2*i)
  else:print('failed',name,flush=True);return
 b=dest.read_bytes();assert valid(b)
 print(name,len(b),flush=True)
 return dict(file=name,bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),url=url)
def axes(y):return 'https://tds.hycom.org/thredds/dodsC/GLBv0.08/expt_53.X/data/'+str(y)
def load(y):
 q=list(filter(None,(raw/('axes'+str(y))).read_text().splitlines()))[-8:]
 d,lat,lon,t=[np.fromstring(s,sep=',')for s in q[1::2]]
 assert d[0]==0 and len(lat)==3251 and len(lon)==4500 and len(t)>1000 and np.all(np.diff(t)>0)
 return lat,lon,t
def runjobs(name,jobs,n=2):
 with concurrent.futures.ThreadPoolExecutor(n)as pool:out=list(pool.map(lambda j:get(*j),jobs))
 good=[r for r in out if r]
 if good:write(name,good)
 return len(good)==len(jobs)
def clock(t):return (t-dt.datetime(2000,1,1)).total_seconds()/3600
def jobs():
 items=list(csv.DictReader(open('cohort.csv')))
 yy=sorted({y for r in items for y in range(stamp(r['start']).year,stamp(r['stop']).year+1)})
 ready=runjobs('axes',[(f'axes{y}',axes(y)+'.ascii?depth,lat,lon,time',lambda b:len(b)>120000 and b'time['in b)for y in yy])
 print('axes',ready,flush=True)
 wind={};ocean={};hc={}
 for r in items:
  start,end=stamp(r['start']),stamp(r['stop'])
  for day,stop in split(start-dt.timedelta(hours=12),end+dt.timedelta(hours=13)):
   y,m=day.year,day.month
   for v in 'uv':
    sub=f'[{day.day-1}:1:{stop.day-1}][0:1:0][339:1:445][862:1:979]'
    n=stop.day-day.day+1
    url=f'https://thredds.nci.org.au/thredds/dodsC/gb6/BRAN/BRAN2023/daily/ocean_{v}_{y}_{m:02}.nc.dods?{v}'+sub
    name=f'{v}_{day:%Y%m%d}_{stop:%d}'
    ocean['20'+name]=('20'+name,url.replace('BRAN2023','BRAN2020'),lambda b,n=n: b'Data:\n'in b and len(b.split(b'Data:\n',1)[1])==40+4*107*118*n+8*(n+107+118+1))
    if y>=2010:ocean['23'+name]=('23'+name,url,ocean['20'+name][2])
  for y in range(start.year,end.year+1):
   t0=dt.datetime(y,1,1);t1=dt.datetime(y+1,1,1)-dt.timedelta(hours=3)
   a=(max(start,t0)-t0).total_seconds()/21600;b=(min(end,t1)-t0).total_seconds()/21600
   for v in ['uwnd','vwnd']:
    name=f'{v}_{y}_{int(a)}_{int(b)}'
    url=f'https://psl.noaa.gov/thredds/dodsC/Datasets/ncep.reanalysis/surface_gauss/{v}.10m.gauss.{y}.nc.ascii?{v}[{int(a)}:1:{int(b)}][61:1:70][45:1:55]'
    wind[name]=(name,url,lambda b: b'Dataset'in b and b'[0][0]'in b and b'.lon['in b)
   if not (raw/f'axes{y}').exists():continue
   lat,lon,t=load(y);i=np.searchsorted(lon,92.25);j=np.searchsorted(lat,-35.56)
   lo=max(0,np.searchsorted(t,clock(start),'right')-1);hi=min(len(t)-1,np.searchsorted(t,clock(end)))
   for k in range(lo,hi+1,64):
    l=min(hi,k+63);n=l-k+1
    sub=f'[{k}:1:{l}][0:1:0][{j-60}:1:{j+60}][{i-65}:1:{i+65}]'
    url=axes(y)+'.dods?water_u.water_u'+sub+',water_v.water_v'+sub
    name=f'h{y}_{k}_{l}'
    hc[name]=(name,url,lambda b,n=n:b'Data:\n'in b and len(b.split(b'Data:\n',1)[1])==8*(2+n*121*131))
 with concurrent.futures.ThreadPoolExecutor(3)as pool:
  J=[pool.submit(runjobs,tag,list(d.values()),n)for tag,d,n in [('wind',wind,1),('ocean',ocean,1),('hycom',hc,2)]]
  print('complete',[j.result()for j in J])
if __name__=='__main__':jobs()
