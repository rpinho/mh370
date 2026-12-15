import math,csv,datetime,collections
from pathlib import Path
sites={'A':(-34.81045,92.69278),'B':(-34.81773,92.70389),'C':(-34.78569,92.62271),'W':(-35.697,91.241),'SE':(-35.870,92.435),'south':(-37.75,89.5),'north':(-32.5,95.5)}
def dist(a,b):
 lat1,lon1=map(math.radians,a)
 lat2,lon2=map(math.radians,b)
 return 12742.0*math.asin(math.sqrt(math.sin((lat1-lat2)/2)**2+math.cos(lat1)*math.cos(lat2)*math.sin((lon1-lon2)/2)**2))
def rows(path):
 with open(path,newline='') as f:
  data=csv.reader(f); next(data); next(data)
  for id,t,y,x,loss,death in data:
   st='unknown' if loss.startswith('1970') else 'off' if loss and loss<=t else 'on'
   yield id,t,(float(y),float(x)),st
def ids(radius=125):
 return sorted({id for id,t,p,s in rows('near.csv') if any(dist(a,p)<=radius for a in sites.values())})
if __name__=='__main__':
 sel=ids()
 print('IDs',len(sel))
 dates=[(t,id) for id,t,p,s in rows('near.csv') if t.startswith('2014')]
 print('before',max((x for x in dates if x[0]<'2014-03'),default=None),'after',min((x for x in dates if x[0]>'2014-03'),default=None))
 for k,a in sites.items():
  print(k,sorted((round(dist(a,p),1),id,p,st) for id,t,p,st in rows('march.csv'))[:2])
  print('IDs',[(r,len({id for id,t,p,st in rows('near.csv') if dist(a,p)<r})) for r in [10,50,125]])
