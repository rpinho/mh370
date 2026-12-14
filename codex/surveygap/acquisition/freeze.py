"""Private native tile extracts. Run in ../ with PYTHONPATH=src and previously validated sparse rasters."""
import json,hashlib,zlib
import rasterio,tifffile,numpy as np
from loc import *
from rasterio.windows import Window
from concurrent.futures import ThreadPoolExecutor
def build(name):
 f=Path('raw')/(name+'.tif')
 store=Path('src/data')
 target=store/(name+'.blocks')
 coords=[register(32746)(p.mean(axis=0))for p in centers()]
 sha=lambda x:hashlib.sha256(x).hexdigest()
 with rasterio.open(f)as r,tifffile.TiffFile(f)as tf,f.open('rb')as stream:
    p=tf.pages[0]
    assert p.compression==8 and p.predictor==1 and p.tilewidth==p.tilelength==512
    assert r.crs.to_epsg()==4326 and r.transform.b==r.transform.d==0
    data=dict(shape=r.shape,dtype=p.dtype.str,trans=list(r.transform)[:6],nodata=r.nodata,blocks={},windows=[])
    widths=(r.width+511)//512
    required=set()
    for q in coords:
        i,j=r.index(*q);u=420
        win=r.read(1,window=Window(j-u,i-u,2*u+1,2*u+1))
        data['windows'].append([i,j,u,sha(win.tobytes())])
        for row in range((i-u)//512,(i+u)//512+1):
         for col in range((j-u)//512,(j+u)//512+1):required.add((row,col))
    with target.open('wb')as out:
      for row,col in sorted(required):
        k=row*widths+col
        stream.seek(p.dataoffsets[k]-4)
        n=p.databytecounts[k]
        assert int.from_bytes(stream.read(4),'little')==n
        v=stream.read(n)
        assert stream.read(4)==v[-4:]
        first=np.frombuffer(zlib.decompress(v),dtype=p.dtype).reshape(512,512)
        second=r.read(1,window=Window(col*512,row*512,512,512))
        assert np.array_equal(first,second)
        data['blocks'][f'{row},{col}']=[out.tell(),n,sha(v),p.dataoffsets[k]]
        out.write(v)
    print(name,len(data['blocks']),target.stat().st_size)
    (store/(name+'.json')).write_text(json.dumps(data,indent=2)+'\n')
if __name__=='__main__':
 with ThreadPoolExecutor(4)as e:list(e.map(build,['tiles0','tiles1','tiles2','gp']))
