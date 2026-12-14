from pathlib import Path
import csv,hashlib,datetime as dt,collections
from fetch import DAYS
def read(f):return list(csv.DictReader(open(f)))
def save(p,rows):
 with open(p,'w')as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader()
  for row in rows:w.writerow({k:(f'{v:.17g}' if isinstance(v,float)else v)for k,v in row.items()})
def digest(v):return hashlib.sha256(v).hexdigest()
def key(id,date):return digest(f'307391|{id}|{date}'.encode())
def load():
 src={r['file']:r for r in read('sources.csv')}
 assert len(src)==14 and len(read("sources.csv"))==15
 def datefile(date):
  p='buoys/'+str(date)+'.csv'
  assert digest(Path(p).read_bytes())==src[p]['sha256']
  q=read(p)[1:];m={v['ID']:v for v in q}
  assert all(v['time']==str(date)+'T00:00:00Z'for v in q)and len(m)==len(q)
  return m
 old={q['ID']for q in read('prior.csv')}
 options=collections.defaultdict(list)
 for date in DAYS:
  starts=datefile(date)
  for id,r in starts.items():
   x=float(r['longitude']);y=float(r['latitude'])
   if not (40<=x<=105 and -42<=y<=-5):continue
   dropped=r['drogue_lost_date']
   if not ('1970-01-01T00:00:00Z'<r['deploy_date']<=r['time'] and dropped>=r['deploy_date']):continue
   attached=dropped>str(date+dt.timedelta(days=90))+'T00:00:00Z'
   if dropped>r['time']and not attached:continue
   label='attached'if attached else ('prior'if id in old else 'new')
   if attached and id in old:continue
   options[id,label].append((date,r,x,y))
 out=[]
 for (id,label),vals in options.items():
  if label=='attached' and (id,'new')in options:continue
  ix=min(range(len(vals)),key=lambda i:key(id,vals[i][0]))
  for i,(date,r,x,y)in enumerate(vals):
   if i!=0 and i!=ix:continue
   out.append(dict(id=id,group=label,first=int(i==0),hashed=int(i==ix),eligible=len(vals),day=str(date),wmo=r['WMO'],deploy=r['deploy_date'],loss=r['drogue_lost_date'],type=r['typebuoy'],depth=r['DrogueCenterDepth'],x=x,y=y,local=int(80<=x<=105 and -42<=y<=-28)))
 assert len({r['id']for r in out if r['first']})==sum(r['first']for r in out)
 save('starts.csv',out)
 print(collections.Counter((q['group'],q['day'])for q in out if q['first']))
 endpoints=[]
 for d in [30,90]:
  byday={str(date):datefile(date+dt.timedelta(days=d))for date in DAYS}
  for z in out:
   r=byday[z['day']].get(z['id'])
   if r:assert [r[k]for k in ['WMO','deploy_date','drogue_lost_date']]==[z[k]for k in ['wmo','deploy','loss']]
   endpoints.append(dict(id=z['id'],day=z['day'],duration=d,valid=int(bool(r)),x=float(r['longitude'])if r else '',y=float(r['latitude'])if r else ''))
 save('endpoints.csv',endpoints)
if __name__=='__main__':load()
