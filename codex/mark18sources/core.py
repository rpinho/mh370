import numpy as np, csv,json,hashlib
from pathlib import Path
import shapely as sh
from shapely.geometry import shape,Polygon
from pyproj import Transformer,Geod
from PIL import Image
W=Path('../..')
cap=W/'surveyinfill/src/data'
ref=W/'markradio15/src'
trk=Transformer.from_crs(4326,32746,always_xy=True)
eq=Transformer.from_crs(4326,6933,always_xy=True)
tr=Transformer.from_crs(4326,'+proj=aeqd +lat_0=-36 +lon_0=92.25 +ellps=WGS84 +units=km',always_xy=True)
def archive(path):
    return json.JSONDecoder().raw_decode(path.read_text().split('(',1)[1])[0]
def collect(path,key,label):
    return [shape(f['geometry'])for f in json.load(open(path))['features']if f['properties'].get(key)==label]
def site():
    return sh.union_all(collect(ref/'areas.geojson','group','oi2018'))
def vectors():
    web=site()
    other,=collect(ref/'oi_coverage.geojson','layer','oi2018')
    sites=sh.union_all(collect(cap/'oi-2018-sites.geojson','kind','site'))
    progress=sh.union_all(collect(cap/'oi-2018-coverage-traced.geojson','kind','covered'))
    raw=archive(cap/'areas3.js')['areas']
    shapes={k:Polygon(raw[k][2]).buffer(0)for k in ('OI2018','ATSB','ATSBB','ATSBC')}
    c=shapes.pop('OI2018')
    return {'web18':web,'other18':other,'sites':sites,'progress':progress,'CAP_outer':c,
        'CAP_ATSB':shapes['ATSB'],'CAP_band':c-shapes['ATSB'],'CAP_all':c-sh.union_all(list(shapes.values()))}
def data(key):
    a=np.load(W/'markwide/src/dhj0valid_enclosed.npz')[key]
    i,j,k=a[a[:,0]==1005,1:].astype(int).T
    assert sum(k-j)=={'possible':1220191,'witness':1202534}[key]
    return i,j,k
def centers(key):
    i,j,k=data(key)
    n=k-j
    p=np.repeat(np.arange(len(j)),n)
    x=j[p]+np.arange(n.sum())-(np.cumsum(n)-n)[p]
    return 84.98+.000275*(x+.5),-32.61-.000225*(i[p]+.5)
def geometry():
    i,j,k=data('possible')
    return sh.union_all(sh.box(84.98+.000275*j,-32.61-.000225*(i+1),
                               84.98+.000275*k,-32.61-.000225*i))
def areakm(g):return sh.transform(g,eq.transform,interleaved=False).area/1e6
def proj(g):return sh.transform(sh.segmentize(g,.001),tr.transform,interleaved=False)
def save(f,fields,rows):
    with open(f+'.csv','w') as fp:
        w=csv.writer(fp,lineterminator='\n');w.writerow(fields.split())
        for r in rows:w.writerow([round(float(x),7)if isinstance(x,(float,np.floating))else x for x in r])
