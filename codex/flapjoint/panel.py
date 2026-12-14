from fetch import *
import csv,re,numpy as np
def write(name,head,rows):
 with open(name+'.csv','w')as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(head.split());w.writerows(rows)
def unpack(data,meta,b):
 a=meta.split('    lat {')[0]
 def num(k,default=None):
  t=re.search(r'\b'+k+r' ([^;]+);',a)
  return float(t[1]) if t else default
 head,data=data.split(b'Data:\n')
 typ='Float32' if b=='chlor_a'else 'Int16'
 assert re.search(r'String product_name "([^"]+)";',meta)[1].encode()in head
 n,m=map(int,re.search(rb"lat = ([0-9]+)\]\[lon = ([0-9]+)",head).groups())
 assert f'{typ} {b}[lat = {n}][lon = {m}]'.encode()in head
 arrays=[]
 for cnt,dtp in [(n*m,'>f4'if typ=='Float32'else '>i4'),(n,'>f4'),(m,'>f4')]:
  assert (np.frombuffer(data,'>i4',2)==cnt).all()
  arrays.append(np.frombuffer(data,dtp,cnt,8).astype(float));data=data[8+4*cnt:]
 v,y,x=arrays
 assert not data
 sy=(y>-39)&(y<-37);sx=(x>89)&(x<94)
 assert np.max(abs(y[sy]+37+(np.arange(48)+.5)/24))<3e-5 and np.max(abs(x[sx]-89-(np.arange(120)+.5)/24))<3e-5
 v=v.reshape(n,m)[np.ix_(sy,sx)]
 ok=(v!=num('_FillValue'))&(v>=num('valid_min'))&(v<=num('valid_max'))
 return np.where(ok,v*num('scale_factor',1)+num('add_offset',0),np.nan),np.cos(np.deg2rad(y[sy]))[:,None]
def read():
 files=[];out=[];cube={}
 poc={r['year']+r['doy'].zfill(3):r for r in csv.DictReader(open('../../flapprior/src/years.csv'))}
 items=[(n,b,raw/(n+'.dods'),raw/(n+'.das'))for n,b,u in inventory()]
 for stamp,r in poc.items():
  items.append((stamp+'_poc','poc',Path('../../flapprior/src')/r['file'],raw/(stamp+'_poc.das')))
  for b in ('Kd_490','adg_443'):
   path=Path('../../flapopticalhistory/raw')/(stamp+'_'+b)
   items.append((path.name,b,path.with_suffix('.dods'),path.with_suffix('.das')))
 for name,b,p,m in items:
  y,j=int(name[:4]),int(name[4:7])
  for f in (p,m):
   sha=hashlib.sha256(f.read_bytes()).hexdigest()
   if f.with_suffix(f.suffix+'.json').is_file():
    r=json.loads(f.with_suffix(f.suffix+'.json').read_text());assert r['sha256']==sha
    url=r['url']
   else:
    r=poc[name[:7]];assert r['sha256']==sha;url=r['url']
   files.append([str(f),sha,url])
  meta=m.read_text();data=p.read_bytes()
  assert b'AQUA_MODIS.'+(dt.date(y,1,1)+dt.timedelta(days=j-1)).strftime('%Y%m%d').encode() in data[:240]
  a,c=unpack(data,meta,b)
  if y==2014 and j==81:
   for bad in (data[:-4],data[:2000],data.replace(b'Data:\n',b'Data:\n\0\0\0\0',1)):
    try:unpack(bad,meta,b)
    except (AssertionError,ValueError):pass
    else:raise AssertionError('bad payload')
  period=re.search(r'String temporal_range "([^"]+)"',meta)[1]
  valid=np.isfinite(a)
  assert period=='8-day' or (y==2022 and j in (89,97))
  if valid.any():
   mw=np.nansum(a*c)/(valid*c).sum();mu=np.nanmean(a)
  else:mw=mu=np.nan
  out.append([y,j,b,period,int(valid.sum()),mu,mw])
  if period=='8-day':cube[y,j,b]=np.array([mu,mw,valid.mean()])
 assert len(items)==528
 write('measurements','year day band period cells mean weighted',out)
 write('sources','file sha256 url',files)
 return cube
if __name__=='__main__':
 cube=read()
 printed=dict(chlor_a=(4.32,1),poc=(3.48,1),Rrs_412=(-1.65,20),Rrs_555=(1.46,2),bbp_443=(1.44,2),adg_443=(1.27,3),Kd_490=(3.36,1),pic=(.45,7))
 primary=['chlor_a','poc','Kd_490']
 rows=[];panel=[];corr=[]
 for method in [0,1]:
  for band,(z0,r0) in printed.items():
   x=np.array([cube[y,81,band][method]for y in range(2003,2024)])
   peer=np.delete(x,11)
   z=(x[11]-peer.mean())/peer.std(ddof=1)
   rank=1+sum(peer>x[11])
   rows.append([method,band,z0,round(z,4),r0,rank]);print(rows[-1])
  for end in [2023,2024]:
   for gate in [0,.25,.5]:
    for day in (65,73,81,89,97):
     years=[y for y in range(2003,end+1)if all((y,day,b)in cube and cube[y,day,b][2]>=gate for b in primary)]
     x=np.array([[cube[y,day,b][method]for b in primary]for y in years])
     assert np.isfinite(x).all()
     for j,y in enumerate(years):
      others=np.delete(x,j,axis=0);z=(x[j]-others.mean(0))/others.std(0,ddof=1)
      ranks=1+(others>x[j]).sum(0)
      panel.append([method,end,gate,day,y,len(years),*ranks,*np.round(z,5),round(min(z),5),int(max(ranks)==1)])
     if day==81 and end==2023 and gate==0:
      for grp in (x,np.delete(x,11,axis=0)):
       co=np.corrcoef(grp.T)
       corr.append([method,len(grp),co[0,1],co[0,2],co[1,2]])
 write('table3','weighted band printed_z measured_z printed_rank rank',rows)
 write('correlations','weighted n chl_poc chl_kd poc_kd',corr)
 write('panel','weighted lastyear gate day year n r_chl r_poc r_kd z_chl z_poc z_kd min_z all_top',panel)
