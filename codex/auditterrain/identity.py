import numpy as np,hashlib,json,csv
from PIL import Image
from pathlib import Path
from pyproj import Geod
geod=Geod(ellps='WGS84')
b=json.load(open('provenance.json'))
def tile(folder,name,item):
 p=Path(folder)/name
 assert p.stat().st_size==item['bytes']
 assert hashlib.sha256(p.read_bytes()).hexdigest()==item['sha256']
 im=Image.open(p)
 dx,dy=im.tag_v2[33550][:2]
 x,y=im.tag_v2[33922][3:5]
 return np.array(im),(x+dx/2,y-dy/2,dx,dy)
def hashgrid(v):return hashlib.sha256(v.astype('<f4').tobytes()).hexdigest()
rows=[]
for rec in json.load(open('armada.json')):
 name=Path(rec['path']).name
 m=b[name[6:-4]]
 assert m['source']=='gmrt_gridserver_med_fresh'and 'resolution=med' in m['url']
 u,(x,y,dx,dy)=tile('small',name,rec)
 v,(x0,y0,dx0,dy0)=tile('wide',name,m)
 n,k=u.shape
 # Match by the declared first pixel centres only. Never search depth values for best shift.
 start=round((x-x0)/dx0)
 assert y==y0 and dy==dy0 and v.shape[0]==n and start>=1 and start+k<v.shape[1]
 col=x+(k-1)*dx
 yc=y-n/2*dy
 z=v[:,start:start+k]
 valid=np.isfinite(u)
 assert np.array_equal(valid,np.isfinite(z)) and np.array_equal(u[valid],z[valid])
 assert hashgrid(u)==hashgrid(z)
 neg=[]
 for delta in [-1,1]:
  edge=v[:,start+delta:start+delta+k]
  neg.append(int(np.sum(valid&(edge==u))))
 delta_m=max(geod.inv(x,yc,x0+dx0*start,yc)[2],geod.inv(col,yc,x0+dx0*(start+k-1),yc)[2])
 rows.append(dict(sector=m['sector'],start_column=start,rows=n,cols=k,valid=int(sum(valid.ravel())),nodata=int((~valid).sum()),exact=int((u==z).sum()),left_exact=neg[0],right_exact=neg[1],pitch_east_m=round(geod.inv(x,yc,x+dx,yc)[2],2),pitch_south_m=round(geod.inv(x,yc,x,yc-dy)[2],2),max_x_delta_at_midlat_m=round(delta_m,2),float32_sha256=hashgrid(u)))
assert len(rows)==7
with open('identity.csv','w')as f:
 w=csv.DictWriter(f,list(rows[0]));w.writeheader();w.writerows(rows)
for k in ['valid','nodata','exact','left_exact','right_exact']:print(k,sum(v[k] for v in rows))
