from pathlib import Path
from pyproj import Geod
import hashlib,csv,sys
x0,y0=94.1292,5.3686
g=Geod(ellps='WGS84')
def run(p):
 assert hashlib.sha256(p.read_bytes()).hexdigest()=='a462555fcb03ecfa37bb1e04ed28127121bcdaaefa3c8a04a790f291eb2001cb'
 fixed=[
 ('Perak',5+41/60+4.8/3600,98+56/60+18.7/3600),
 ('Rondo',6+4.4/60,95+7.1/60),
 ('Benggala',5+47.6/60,94+58.5/60),
 ('Breueh',5+45/60,95+3.4/60)]
 rows=[]
 def add(n,y,x,cls,months='',obs='',vol=''):
  km=g.inv(x0,y0,x,y)[2]/1000
  if km<=800:rows.append(dict(name=n,y=round(y,7),x=round(x,7),km=round(km,3),kind=cls,months=months,days=obs,bcm=vol))
 for n,y,x in fixed:add(n,y,x,'beaconArea')
 for d in csv.DictReader(open(p)):
  if d['year']=='2014'and float(d['bcm'] or 0)>0:add(d['flare_id'],float(d['lat']),float(d['lon']),d['upstream_class'],d['months_detected'],d['n_det'],d['bcm'])
 rows.sort(key=lambda r:r['km'])
 with open('anchors.csv','w',newline='')as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
 print(len(rows),'sites')
if __name__=='__main__':run(Path(sys.argv[1]))
