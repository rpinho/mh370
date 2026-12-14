from get import *
import numpy as np, datetime as dt
hy='https://tds.hycom.org/thredds/dodsC/GLBv0.08/expt_53.X/data/2014'
def dl(pair):
 k,url=pair;p=Path('../raw')/k
 if not p.exists():
  r=requests.get(url,timeout=90);r.raise_for_status()
  if '.dods?' in url:assert b'Data:\n' in r.content
  p.write_bytes(r.content)
def axes():
 s=Path('../raw/axes').read_text()
 return [np.fromstring(row,sep=',')for row in list(filter(None,s.splitlines()))[-7::2]]
def fetch():
 sources={'axes':hy+'.ascii?depth,lat,lon,time','hydas':hy+'.das'}
 dl(('axes',sources['axes']))
 z,y,x,t=axes()
 t=t-(dt.datetime(2014,3,1)-dt.datetime(2000,1,1)).days*24
 a,b=np.flatnonzero((x>=92)&(x<=97))[[0,-1]]
 c,d=np.flatnonzero((y>=-41)&(y<=-31))[[0,-1]]
 for day in [9,15,19]:
  i,j=np.flatnonzero((t>=(day-1)*24-6)&(t<=day*24+36))[[0,-1]]
  s=f'[{i}:1:{j}][0:1:3][{c}:1:{d}][{a}:1:{b}]'
  sources[f'hy{day}']=hy+'.dods?water_u.water_u'+s+',water_v.water_v'+s
 for v in 'uv':
  B=f'https://thredds.nci.org.au/thredds/dodsC/gb6/BRAN/BRAN2023/daily/ocean_{v}_2014_03.nc'
  W=f'https://psl.noaa.gov/thredds/dodsC/Datasets/ncep.reanalysis/surface_gauss/{v}wnd.10m.gauss.2014.nc'
  sources['br'+v]=B+'.dods?'+v+'[6:1:21][0:1:1][339:1:445][910:1:970]'
  sources['wd'+v]=W+'.ascii?'+v+'wnd[258:1:330][61:1:70][45:1:55]'
  sources['br'+v+'das']=B+'.das';sources['wd'+v+'das']=W+'.das'
 with cf.ThreadPoolExecutor(3)as pool:list(pool.map(dl,sources.items()))
 with open('ocean.csv','w') as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(['file','url']);w.writerows(sources.items())
if __name__=='__main__': fetch()
