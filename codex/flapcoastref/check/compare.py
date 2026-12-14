from geo import *
import csv,datetime as dt
from collections import Counter
def stamp(x):return round(dt.datetime.fromisoformat(x).timestamp()/3600)
def stampstr(t):return dt.datetime.fromtimestamp(int(t)*3600,tz=dt.timezone.utc).strftime('%Y-%m-%dT%H:00Z')
start,end=stamp('2014-03-08T00:00Z'),stamp('2015-07-30T00:00Z')
def load(k):
 d={};r=csv.DictReader(open('raw/'+k+'.csv'));next(r)
 for row in r:
  key=int(row['ID']),stamp(row['time'])
  assert key not in d and (k!='6hour' or key[1]%6==0)
  d[key]=row
 return d
def pos(r):return float(r['longitude']),float(r['latitude'])
def status(r):
 dl=r['drogue_lost_date']
 if not dl:return 'attached'
 if not stamp(dl) or stamp(dl)==stamp(r['time']):return 'unknown'
 return 'lost' if stamp(r['time'])>stamp(dl)else'attached'
def valid(t,p):
 x,y=p
 return start<=t<end and 54<=x<=59 and -23<=y<=-18
def limit(d):return {k:r for k,r in d.items()if valid(k[1],pos(r))}
def pre(d,shore):
 a=np.array(list(map(pos,d.values())))
 for k,s in shore.items():
  dd=s.km(a)
  for r,m in zip(d.values(),dd):r[k]=m
def brief(d,shore):
 print('N',len(d),len(set(i for i,t in d)),Counter(status(r)for r in d.values()))
 for id in sorted(set(i for i,t in d)):
  a=[r for (i,t),r in d.items()if i==id];print(id,len(a),a[0].get('location_type','-'),status(a[0]),*[f'{k} {min(q[k]for q in a):.3f}'for k in shore])
if __name__=='__main__':
 shore=shores()
 for k in ['hourly','6hour']:
  d=limit(load(k));pre(d,shore);brief(d,shore)
