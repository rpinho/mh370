from extract import sites
from pyproj import Geod
import numpy as np,json,csv
g=Geod(ellps='WGS84')
def bearing(h):return round((h+90)%180)%180
rng=np.random.default_rng(499)
h=rng.uniform(0,180,4096)
a=np.array([bearing(x)for x in h])
assert all(bearing(t+180)==v for t,v in zip(h,a))
assert np.max(abs((a-h)%180-90))<=.5
assert (np.abs((a-rng.permutation(h))%180-90)<=.5).sum()<65
rows=[]
for ft in json.load(open('p2.geojson'))['features']:
 p=ft['properties']
 d=g.inv(*sites()['13102'],*ft['geometry']['coordinates'])[2]/1000
 if d>65 or not p['HEADING_D']:continue
 head=p['HEADING_D']
 result=[]
 for mode in ['bilinear','spline']:
  r=list(csv.DictReader(open(mode+'.csv')))
  assert len(r)==180
  def pair(angle):return int(r[angle]['both']),int(r[angle]['pairs'])
  result.extend(pair(bearing(head)))
  result.append(max(pair(bearing(head+t))[0]for t in range(-10,11)))
 rows.append([round(d,3),p['CONTACT_RE'],head,bearing(head),*result])
with open('headings.csv','w')as f:
 w=csv.writer(f);w.writerow('km reference heading nearest_cross bilinear n max10 cubic n3 max10c'.split());w.writerows(sorted(rows))
