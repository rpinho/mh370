from coast import *
import gzip,csv,datetime as dt,json,collections
from functools import lru_cache
def save(name,rows):
 with open(name+'.csv','w')as out:
  w=csv.DictWriter(out,fieldnames=rows[0].keys(),lineterminator='\n');w.writeheader()
  for r in rows:w.writerow({k:round(v,6)if isinstance(v,(float,np.floating))else v for k,v in r.items()})
@lru_cache(None)
def hour(s):return int(dt.datetime.fromisoformat(s).timestamp()/3600)if s else -1
def parse():
 ids={};tracks=collections.defaultdict(list)
 with gzip.open('raw/gdp.csv.gz','rt')as f:
  r=csv.reader(f);hdr=next(r);unit=next(r);assert hdr[:4]==['ID','time','latitude','longitude']
  for row in r:
   i,t,y,x,*attrs=row
   old=ids.setdefault(i,attrs)
   assert old==attrs,(i,old,attrs)
   tracks[i].append((hour(t),float(x),float(y)))
 tables=[];bounds=[];samples=[]
 for i in sorted(tracks):
  attrs=ids[i]
  start,end,y,x,loss,death,buoy=attrs
  x=float(x);y=float(y)
  begin=hour(start);end=hour(end);loss=hour(loss)
  series=np.array(sorted(tracks[i]))
  assert np.isfinite(series).all()
  assert np.all(np.diff(series[:,0])>=6)
  L=len(samples);samples.extend(series)
  tables.append(dict(id=i,buoy=buoy,start=begin,end=end,last=series[-1,0],end_lon=x,end_lat=y,loss=loss,death=int(death),begin=L,stop=len(samples)))
 return tables,np.array(samples)
def lines():
 tables,samples=parse()
 print(len(tables),len(samples))
 save('meta',tables)
 D=np.stack([list(v.values())[2:] for v in tables])
 calc=np.flatnonzero(np.isfinite(D[:,3]))
 last=np.array([int(tables[i]['stop'])-1 for i in calc])
 print('diff end-last',(D[calc,1]-samples[last,0]).min(),np.percentile(D[calc,1]-samples[last,0],[10,50,90]))
 ends=D[calc,3:5]
 ends[:,0]=(ends[:,0]+180)%360-180
 distance=d_geo(samples[last,1:],ends)
 close=(abs(D[calc,1]-samples[last,0])<=24)
 print('close',close.sum(),'loc',np.percentile(distance[close],[0,25,50,75,90,99,100]))
 print('missing_loss',sum(D[:,5]<0),'unknown',sum(D[:,5]==0),'same end',sum(D[:,1]==D[:,5]),'code',collections.Counter(D[:,6]))
 print('times',samples[:,0].min(),samples[:,0].max(),'date diff',np.unique(D[calc,1]%24))
 return tables,samples
if __name__=='__main__':lines()
