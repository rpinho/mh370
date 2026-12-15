"""Extract existing local products. Run from work/shadow_check only, offline."""
import os, sys, json, math, shutil, hashlib
from pathlib import Path
import numpy as np
from pyproj import Geod
root=Path.cwd().parent
target=Path.cwd()/'analysis'/'data'
os.chdir(root/'north')
sys.path.insert(0,str(root/'north'))
from index import Raster
g=Geod(ellps='WGS84')
contacts={f['properties']['CONTACT_RE'].split('_')[0]:f for f in json.load(open(root/'contacts'/'p2.geojson'))['features']}
sites=['FE0086','FE0152','FE0150','FS0056','FE0116','FD0078']
web=['FE0086','FE0152','FE0019','HH0009','FE0133','FE0090','FE0005','FS0056','FE0150','FD0292','FD0268','FD0302','FD0310','FE0154','RMSFD002','FD0309','HH0023','FE0130']
manifest={}
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for n,i in [(s,1) for s in sites]+[('FS0056',0)]+[(s,2) for s in web]:
 f=contacts[n];x,y=f['geometry']['coordinates'];a=f['properties']
 tag=['AUV','DT','Web'][i]+'_'+n
 assert a['HEADING_D']
 m={'meta':{k:a[k] for k in ['CONTACT_RE','CONTACT_DE','CONTACT_WI','CONTACT_LE','CONTACT_HE','CONTACT_SH','RANGE_CONT','FISH_HEIGH','HEADING_D','PING_NO']},'lon':x,'lat':y}
 if i==2:
  t=32768;col=(x+180)/360*t;row=(1-math.asinh(math.tan(math.radians(y)))/math.pi)/2*t
  p=root/'contacts'/'tiles'/f'{n}_15.png'
  file=tag+'.png'
  m.update(col=int(col),row=int(row),file=file,sha=sha(p),url=f'https://mh370-tiles.ausseabed.gov.au/MH370_Phase2_5m_WGS84/L15R{int(row)}C{int(col)}.png')
  shutil.copy(p,target/file)
 else:
  r=Raster(i,0);j,k=r.xy(x,y);xx=np.arange(j-256,j+257);yy=np.arange(k-256,k+257)
  Z=np.full((513,513),-1,dtype=np.int16);src={}
  for u in np.unique(xx//512):
   for v in np.unique(yy//512):
    b=int(u+v*r.cols)
    p=root/'fields'/'tiles'/f'{i}_{b}.npy'
    if not p.exists():continue
    A=np.load(p);iy,ix=yy//512==v,xx//512==u
    Z[np.ix_(iy,ix)]=A[np.ix_(yy[iy]%512,xx[ix]%512)]
    src[p.name]=sha(p)
  assert Z.min()>=0 and Z.max()<=255
  X=(r.left+(xx+.5)*r.dx-x)*g.inv(x,y,x+r.dx,y)[2]/r.dx
  Y=(r.top-(yy+.5)*r.dy-y)*g.inv(x,y,x,y+r.dy)[2]/r.dy
  file=tag+'.npz';np.savez_compressed(target/file,z=Z.astype(np.uint8),X=X,Y=Y)
  m.update(col=int(j),row=int(k),file=file,sha=sha(target/file),tile_sha256=src)
 manifest[tag]=m
(target/'manifest.json').write_text(json.dumps(manifest,indent=2))
