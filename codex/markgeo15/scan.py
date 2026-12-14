import numpy as np, rasterio as rio
import csv,json
from components import labels
frozen=[x for x in csv.DictReader(open('frozen.csv')) if x['has_disk']=='yes']
assert len(frozen)==15
with rio.Env(GDAL_CACHEMAX=300000000),rio.open('../../surveygap/raw/gp.tif') as src:
    assert src.crs.to_epsg()==4326 and src.nodata is None and src.dtypes==('uint16',)
    t=src.transform
    h,w=src.shape
    assert t.a>0 and t.e<0 and t.b==t.d==0
    meta={'west':t.c,'north':t.f,'dx':t.a,'dy':-t.e,'shape':src.shape}
    print(meta)
    json.dump(meta,open('metadata.json','w'),indent=1)
    sites=np.array([src.index(float(x['test_lon']),float(x['test_lat'])) for x in frozen],dtype='i4')
    def blocks():
        for y in range(0,h,512):
            arr=src.read(1,window=((y,min(y+512,h)),(0,w)))
            yield (arr!=0).view("u1")
    for tag,x in zip(('gp4','gp8'),labels(src.shape,blocks(),sites)):
        print(tag,len(x),x[:,0].sum(),x[x[:,1]==0,0].sum(),x[:,1].sum())
        assert x[:,0].sum()==2717986025
        np.save('tmp/'+tag,x)
flag=np.load('../../markfullscan/src/tmp/flags.npy',mmap_mode='r')
assert flag.shape==((h+3)//4,(w+3)//4)
for tag,x in zip(('union4','union8'),labels(flag.shape,[flag&1],sites//4)):
    print(tag,len(x),x[:,0].sum(),x[x[:,1]==0,0].sum(),x[:,1].sum())
    assert x[:,0].sum()==163633043
    np.save('tmp/'+tag,x)
alt=next(labels(flag.shape,[(flag>>2)&1],sites//4))
print('other4',len(alt),alt[:,0].sum(),alt[alt[:,1]==0,0].sum(),alt[:,1].sum())
assert alt[:,0].sum()==163511242
np.save('tmp/other4',alt)
