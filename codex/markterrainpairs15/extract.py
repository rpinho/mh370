"""Reread original files only to refresh the minimal, self-contained inputs."""
import csv, rasterio
from rasterio.windows import Window
from pyproj import Transformer
import numpy as np
project = Transformer.from_crs(4326,3857,always_xy=True)
def read(path):
    with open('../../'+path) as f:
        return list(csv.DictReader(f))
coords = {(r['source'],r['id']):(float(r['lon']),float(r['lat'])) for r in read('markgeo15/src/components.csv')}
with rasterio.open('../../records/grid.tif') as ds, open('data/pairs.csv','w') as out:
    assert ds.crs.to_epsg()==3857 and ds.transform.a==150 and ds.transform.e==-150
    w=csv.writer(out)
    w.writerow('index source i j lon1 lat1 lon2 lat2 x0 y0'.split())
    for k,r in enumerate(read('marklines15/src/pairs.csv'),1):
        a,b=[coords[(r['source'],r[x])] for x in ['i','j']]
        j,i=ds.index(*project.transform(*np.mean([a,b],axis=0)))
        window=Window(i-72,j-72,145,145)
        dem=ds.read(1,window=window,masked=True).filled(np.nan)
        assert dem.shape==(145,145) and not np.any(np.abs(dem)>1e5)
        np.save('data/grid%02d.npy'%k,dem)
        w.writerow([k,r['source'],r['i'],r['j'],*a,*b,*ds.xy(j-72,i-72)])
    assert k==18
