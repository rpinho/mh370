from extract import *
from pyproj import Transformer
import xml.etree.ElementTree as et
from PIL import Image
from io import BytesIO
def read(name):return gzip.open(name+'.gz').read()
test()
assert b'April  2025'in read('nci1') and b'pw31'in read('nci1')
assert b'404'in read('cloudold.log')and b'404'in read('cloudnew.log')
assert b'cleaned_point_clouds'in Path('catalog.htm').read_bytes()
assert b'TermsAccepted'in read('item923')
titles=et.fromstring(read('csw2')).findall('.//{*}title')
print('GA CSW titles',len(titles))
assert len(titles)==24
for j in [217,801,804]:
 p=Path(f'p{j}.jpeg')
 assert hashlib.sha256(p.read_bytes()).hexdigest()==dict((name,digest)for digest,name in (q.split()for q in open('SHA256SUMS')))[str(p)]
s=np.load('sj.npz')
x,y=Transformer.from_crs(4326,32745,always_xy=True).transform(*s['ll'])
for k in [0,1]:
 dx,dy,L,T=s[f'grid{k}']
 J,I=s[f'xy{k}']
 assert np.array_equal(np.floor((x-L)/dx),J) and np.array_equal(np.floor((T-y)/dy),I)
 visible=np.ptp(s[f'sample{k}'].astype(int),axis=-1)>10
 ii=np.floor((T-y)/dy+.5).astype(int)-I+50
 jj=np.floor((x-L)/dx+.5).astype(int)-J+50
 alt=visible[np.arange(len(ii)),ii,jj]
 assert list(s['row'][alt])==[206,416]
 print('alternate SJ45',k,s['row'][alt])
 print('SJ45',k,'pixel size',round(dx,2),'center color',s['row'][visible[:,50,50]],'neighborhood',visible[:,49:52,49:52].sum((1,2)))
 assert list(s['row'][visible[:,50,50]])==[206,416]
for k in [801,804]:
 rr=[q for q in csv.DictReader(open('fit.csv'))if int(q['plot'])==k and int(q['epsg'])!=3857 and '_'in q['id']]
 print('UTM target range',k,[(min(float(v[z])for v in rr),max(float(v[z])for v in rr))for z in ['strict_km','loose_km','heldout95_km']])
 print('smallest margin',min(float(v['loose_km'])-float(v['heldout95_km'])-float(v['km_px'])for v in rr))
data=list(csv.DictReader(open('region.csv')))
totals=list(csv.DictReader(open('receipts.csv')))
print('reports',sum(int(q['reports'])for q in totals),'regional',len(data))
assert len(data)==sum(int(q['extracted'])for q in totals)
for z in data:
 assert z['date']==f"{int(z['year']):04d}-{int(z['month']):02d}"
 assert 0<=int(z['hour100'])<2400 and 1<=int(z['day'])<=31
lon,lat,pt=np.array([[float(q['lon100'])/100,float(q['lat100'])/100,int(q['pt'])]for q in data]).T
g=Geod(ellps='WGS84');ship=(pt>=0)&(pt<=5)
print('ship PT 0–5',sum(ship))
for q in csv.DictReader(open('survey.csv')):
 if int(q['row'])not in [206,207,386,416,417]:continue
 x,y=float(q['lon']),float(q['lat'])
 d=g.inv(np.full(len(lon),x),np.full(len(lon),y),lon,lat)[2]/1e3
 for use in [ship,pt>=0]:
  idx=np.flatnonzero(use)[d[use].argmin()]
  print(q['row'],'ship' if use is ship else 'all',round(d[idx],3),data[idx]['date'],data[idx]['row'],*[sum(d[use]<=u)for u in [1,5,20,100]])
