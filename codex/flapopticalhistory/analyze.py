from collect import inventory,raw
import re,json,hashlib,csv
import numpy as np
def metadata(n,b,u):
 for s in ('.dods','.ascii','.das'):
  r=json.loads((raw/(n+s+'.json')).read_text())
  assert r['url'].startswith(u+s) and r['code']==200
  assert hashlib.sha256((raw/(n+s)).read_bytes()).hexdigest()==r['sha256']
 m=(raw/(n+'.das')).read_text();t=m.split('    lat {')[0]
 def get(key,s=m):
  return re.search(r'\b'+key+r' ([^;]+);',s).group(1).strip('"')
 assert get('product_name')==u.split('/')[-1]
 version='R2022.0'+('' if int(n[:4])<=2020 else '.1' if n[:4]=='2021' else '.3')
 assert get('processing_version')==version
 assert get('temporal_range')=={'2022089':'2-day','2022097':'3-hour'}.get(n[:7],'8-day') and get('instrument')=='MODIS' and get('platform')=='Aqua'
 assert get('units',t)=='m^-1'
 assert f'Int16 {b}[lat = 50][lon = 122]'.encode() in (raw/(n+'.dods')).read_bytes()
 assert round(float(get('scale_factor',t)),9)==(.0002 if b=='Kd_490' else .0001)
 assert float(get('add_offset',t))==(0 if b=='Kd_490' else 2.5)
 assert [int(get(x,t)) for x in ('_FillValue','valid_min','valid_max')]==([-32767,50,30000] if b=='Kd_490' else [-32767,-30000,25000])
 return get('time_coverage_start'),get('time_coverage_end'),version,get('temporal_range')
def decode(n,b,u):
 s,v=(raw/(n+'.dods')).read_bytes().split(b'Data:\n')
 assert u.split('/')[-1].encode() in s and b.encode() in s
 vals=[];off=0
 for k,sz in [('>i4',6100),('>f4',50),('>f4',122)]:
  assert np.all(np.frombuffer(v,'>i4',2,offset=off)==sz)
  vals.append(np.frombuffer(v,k,sz,offset=off+8).astype('f8'));off+=8+4*sz
 assert len(v)==off
 a,y,x=vals
 assert np.max(abs(y-(90-(np.arange(3047,3097)+.5)/24)))<1e-5
 assert np.max(abs(x-(-180+(np.arange(6455,6577)+.5)/24)))<1.1e-5
 q=a.reshape(50,122)[np.ix_((y>-39)&(y<-37),(x>89)&(x<94))]
 assert q.shape==(48,120)
 return q
def convert(q,b):
 if b=='Kd_490':return np.where((q>=50)&(q<=30000),q/5000,np.nan)
 if b=='adg_443':return np.where((q>=-30000)&(q<=25000),(q+25000)/10000,np.nan)
 raise ValueError(b)
ye=np.arange(3047,3098)
ye=np.clip(90-ye/24,-39,-37)
xe=np.clip(-180+np.arange(6455,6578)/24,89,94)
def areas():
 w=np.outer(-np.diff(np.sin(np.deg2rad(ye))),np.diff(np.deg2rad(xe)))*6371.0088**2
 assert np.count_nonzero(w)==5760 and (w[1:-1,1:-1]>0).all()
 return w[1:-1,1:-1]
W=areas()
def avg(v,w=W):
 ok=np.isfinite(v)
 return np.average(v[ok],weights=w[ok]) if ok.any() else np.nan
def stats(v):
 ok=np.isfinite(v);m=avg(v);pos=np.where(v>0,v,np.nan)
 if not ok.any():return dict(valid=0,missing=v.size,area_km2=0.,fraction=0.,mean=np.nan,unweighted=np.nan,sd=np.nan,p10=np.nan,median=np.nan,p90=np.nan,nonpositive=0,positive_mean=np.nan)
 return dict(valid=ok.sum(),missing=v.size-ok.sum(),area_km2=W[ok].sum(),fraction=W[ok].sum()/W.sum(),mean=m,unweighted=np.nanmean(v),sd=avg((v-m)**2)**.5,p10=np.nanquantile(v,.1),median=np.nanmedian(v),p90=np.nanquantile(v,.9),nonpositive=(v<=0).sum(),positive_mean=avg(pos))
def output(name,rows):
 with open(name+'.csv','w') as f:
  w=csv.DictWriter(f,list(rows[0]),lineterminator='\n');w.writeheader()
  for z in rows:w.writerow({k:f'{v:.10f}' if isinstance(v,float) else v for k,v in z.items()})
def analyze():
 d={};rows=[];pairs=[];links=[]
 for n,b,u in inventory():
  start,stop,version,period=metadata(n,b,u);q=decode(n,b,u);v=convert(q,b);d[n]=v
  s=stats(v);row=dict(year=n[:4],doy=n[4:7],band=b,nominal=u.split('/')[-1].split('.')[1],**s,fill=(q==-32767).sum(),outside_mask=s['missing']-(q==-32767).sum(),global_start=start,global_end=stop)
  rows.append(row);links.append(dict(name=n,url=u,version=version,period=period))
 for row in rows:
  k=row['year']+row['doy']+'_';b=row['band'];var=d[k+b];other=d[k+('Kd_490' if b=='adg_443' else 'adg_443')]
  z=np.where(np.isfinite(other),var,np.nan)
  row.update(both_n=np.isfinite(z).sum(),both_mean=avg(z))
 output('composites',rows);output('products',links)
 return d
if __name__=='__main__':analyze()
