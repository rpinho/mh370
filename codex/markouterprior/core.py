from pathlib import Path
import csv,json
import numpy as np
import shapely as s
from shapely.geometry import shape,box,Point,Polygon,mapping
from pyproj import Transformer,Geod
import rasterio
from scipy.ndimage import label
W=Path('../..')
A=Path('<local>/agy_swarm_1213')
audit=A/'mh370_sonar_audit'
files=['surveygap/raw/gp.tif','turncomplete/raw/dhj_full.tif','markrepeat/raw/phase0.tif','markrepeat/raw/phase1.tif']
geo=Geod(ellps='WGS84')
def read(path):return list(csv.DictReader(open(W/path)))
def save(name,header,rows):
    with open(name+'.csv','w')as fp:
        w=csv.writer(fp,lineterminator='\n')
        w.writerow(header.split())
        for row in rows:w.writerow([round(float(x),9)if isinstance(x,(float,np.floating))else x for x in row])
def geoms(path):return json.load(open(W/path))['features']
def domain():
    bounds=[]
    for p in files:
        with rasterio.open(W/p) as ds:
            assert ds.crs.to_epsg()==4326
            bounds.append(box(*ds.bounds))
    return s.union_all(bounds).difference(bounds[0]),bounds[0]
def areas_xy(p):
    return s.area(s.transform(p,Transformer.from_crs(4326,6933,always_xy=True).transform,interleaved=False))
def parts(p):
    if p.is_empty:return []
    if p.geom_type=='Polygon':return [p]
    if p.geom_type not in ('MultiPolygon','GeometryCollection'):return []
    return [u for v in p.geoms for u in parts(v)]
def valid(p):
    if p.is_valid:return p
    return s.union_all(parts(s.make_valid(p)))
def intersecting(a,b):
    # Positive-area overlap. A boundary touch alone never identifies a source.
    tree=s.STRtree(b)
    i,j=tree.query(a,predicate='intersects')
    q=s.area(s.intersection(np.asarray(a)[i],np.asarray(b)[j]))>0
    return list(zip(i[q].tolist(),j[q].tolist()))
def local_label(blank,row,col):
    z,n=label(blank)
    k=z[row,col]
    if not k:return None,False
    fill=z==k
    clipped=any(q.any()for q in (fill[:,0],fill[:,-1],fill[0],fill[-1]))
    return fill,clipped
def wrap(path,x=9):
    return ','.join(str(a)for a in path)
