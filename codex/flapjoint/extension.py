from panel import *
from before import inventory as early
def earlyitems():
 for r in csv.DictReader(open('../../flapearly/src/manifest.csv')):
  n=r['year']+'_'+r['doy'].zfill(3)
  for fmt in ['dods','das']:
   f=Path('../../flapearly/src/raw')/(n+'.'+fmt)
   u=r['url'] if fmt=='dods' else r['url'].split('.dods')[0]+'.das'
   yield f,r['sha256_'+fmt],u,'poc',int(r['year']),int(r['doy'])
 for name,b,u in early():
  for fmt in ['dods','das']:
   f=raw/(name+'.'+fmt)
   m=json.loads(Path(str(f)+'.json').read_text())
   assert m['url'].startswith(u+'.'+fmt)
   yield f,m['sha256'],m['url'],b,int(name[:4]),int(name[4:7])
def extend():
 paths=[];grids={}
 for f,sha,u,b,y,j in earlyitems():
  assert sha==hashlib.sha256(f.read_bytes()).hexdigest()
  paths.append([str(f),sha,u])
  if f.suffix=='.das':
   m=f.read_text();data=f.with_suffix('.dods').read_bytes()
   assert (dt.date(y,1,1)+dt.timedelta(days=j-1)).strftime('%Y%m%d').encode() in data[:240]
   if 'temporal_range "8-day"'not in m:print('excluded',f);continue
   a,c=unpack(data,m,b);grids[y,j,b]=a
 write('earlysources','file sha256 url',paths)
 assert len(paths)==1056
 for r in csv.DictReader(open('sources.csv')):
  f=Path(r['file']);m=f.read_text() if f.suffix=='.das' else ''
  if 'temporal_range "8-day"'not in m:continue
  y=int(f.stem[:4]);j=int(f.stem[4:7]);b=f.stem[8:]
  if b not in ('chlor_a','poc','Kd_490'):continue
  p=f.with_suffix('.dods')if b!='poc' else Path(next(z['file']for z in csv.DictReader(open('sources.csv'))if z['file'].endswith(f.stem[:7]+'.dods')))
  grids[y,j,b]=unpack(p.read_bytes(),m,b)[0]
 stats=[]
 for j in range(1,98,8):
  for b in ('chlor_a','poc','Kd_490'):
   for end in (2023,2024):
    obs=grids[2014,j,b]
    def mean(a):
     return np.nansum(a*c)/np.sum(np.isfinite(a)*c)
    peers=[grids[y,j,b]for y in range(2003,end+1)if y!=2014 and (y,j,b)in grids and np.isfinite(grids[y,j,b]).any()]
    av=np.array([mean(a)for a in peers]);m=mean(obs)
    same=[]
    for a in peers:
     keep=np.isfinite(obs)&np.isfinite(a)
     if keep.mean()<.25:continue
     same.append(mean(np.where(keep,obs,np.nan))-mean(np.where(keep,a,np.nan)))
    stats.append([end,j,b,np.isfinite(obs).mean(),m,1+sum(av>m),len(av)+1,(m-av.mean())/av.std(ddof=1),sum(x>0 for x in same),len(same)])
    if end==2023:print(j,b,'rank',stats[-1][5:7],'matched',stats[-1][8:])
 write('timing','end day band fraction mean rank n z pair_wins pairs',stats)
if __name__=='__main__':extend()
for end in ('2023','2024'):
 rows=[r for r in csv.DictReader(open('timing.csv')) if r['end']==end and int(r['day'])in (41,49,57)]
 assert len(rows)==9 and all(int(r['rank'])==1 and r['pair_wins']==r['pairs']for r in rows)
 assert sum(int(r['pairs'])for r in rows)==(174 if end=='2023'else 183)
