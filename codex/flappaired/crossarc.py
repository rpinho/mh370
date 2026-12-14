import numpy as np
import csv
from pyproj import Geod
g=Geod(ellps='WGS84')
def read(path):return list(csv.DictReader(open(path)))
a=read('geometry.csv');b=read('../../flaparcref/src/arc.csv');c=read('../../flaparcsource/src/grid.csv');d=read('../../flaparcsource/src/diagnostic.csv')
assert len(a)==len(c)==len(d)==31 and len(b)==124
rows=[]
for j,(r,m,o) in enumerate(zip(a,c,d)):
 lat=float(r['lat'])
 assert lat==float(m['lat_deg'])==float(o['lat_deg'])==-25-.5*j
 def x(h):
  z,=[float(k['request_lon_deg'])for k in b if float(k['lat_deg'])==lat and float(k['height_km'])==h]
  return z
 def dist(u,v):return g.inv(float(u),lat,float(v),lat)[2]
 y=float(m['lon_east_deg'])
 e0=dist(x(0),r['sea']);e1=dist(x(10),r['high'])
 e2=dist(o['ecef_10000m_deg'],x(10))
 assert max(e0,e1)<.001 and e2<30
 u,v=[float(k)for k in (o['ecef_12192m_deg'],o['source_spline_deg'])]
 rows.append([lat,y,float(r['proxy']),x(10),e0,e1,e2,dist(u,v),dist(r['proxy'],y),dist(r['proxy'],x(10)),m['within_description']])
with open('crossarc.csv','w')as f:
 w=csv.writer(f,lineterminator='\n');w.writerow('lat ga proxy high diff_sea_m diff_high_m linear_hermite_m sourceoffset_m proxy_to_ga_m proxy_to_high_m described'.split());w.writerows(rows)
print(np.min(np.array(rows)[:,4:10].astype(float),axis=0),np.max(np.array(rows)[:,4:10].astype(float),axis=0))
