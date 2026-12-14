import numpy as np
import rasterio as rio
import ctypes as ct
from paths import paths
from concurrent.futures import ThreadPoolExecutor
import json,hashlib,os
import grid
Q=5
EPS=1e-6
C=ct.CDLL('./tmp/coarse.so')
arg=ct.c_int
ptr=ct.c_void_p
C.reduce.argtypes=[ptr,arg,arg,arg,ptr,ptr,arg,arg,arg,ptr]
C.reduce.restype=None
C.histogram.argtypes=[ptr,arg,ct.c_size_t,ptr]
C.histogram.restype=None

def aggregate(z,y,x,dhj):
    assert z.dtype in (np.uint8,np.uint16) and z.flags.c_contiguous
    assert x.dtype==y.dtype==np.int32 and x.flags.c_contiguous and y.flags.c_contiguous
    assert x.shape[1]==y.shape[1]==2
    out=np.empty((len(y),len(x)),'u1')
    C.reduce(z.ctypes.data,z.dtype.itemsize,*z.shape,y.ctypes.data,x.ctypes.data,*out.shape,int(dhj),out.ctypes.data)
    return out

def extents(n,step,start,other_step,other_start,exact):
    edges=np.minimum(n,np.arange(0,n+Q,Q))
    if exact:t=edges;eps=0.
    else:t=(start-other_start+step*edges)/other_step;eps=EPS
    return np.stack([np.floor(t[:-1]-eps),np.ceil(t[1:]+eps)],1).astype('i4')

def clip(bounds,n):
    low,high=np.clip([bounds[0,0],bounds[-1,1]],0,n)
    return int(low),int(high),bounds-low

def scan(k):
    with rio.open(paths[k]) as src:
        m=src.transform; t=grid.transform
        assert src.crs.to_epsg()==4326 and m.b==m.d==0 and m.a>0>m.e
        assert src.count==1 and src.nodata==[None,256,None,0][k]
        assert src.tags()['AREA_OR_POINT']=='Area'
        ys=extents(grid.shape[0],t.e,t.f,m.e,m.f,False)
        xs=extents(grid.shape[1],t.a,t.c,m.a,m.c,False)
        result=np.memmap('tmp/f%d'%k,mode='w+',shape=(len(ys),len(xs)),dtype='u1')
        hx=np.zeros(65536,'u8')
        xa,xb,x=clip(xs,src.width)
        ya,yb,_=clip(ys,src.height)
        assert (ya,xa,yb,xb)==(0,0,src.height,src.width)
        last=ya
        # Full native strips. Count their overlap rows only once.
        for j in range(0,len(ys),192):
            a,b,y=clip(ys[j:j+192],src.height)
            if b<=a:continue
            assert a<=last<=b
            z=src.read(1,window=((a,b),(xa,xb)))
            assert z.shape==(b-a,xb-xa)
            new=z[last-a:]
            C.histogram(new.ctypes.data,new.itemsize,new.size,hx.ctypes.data)
            last=b
            result[j:j+len(y)]=aggregate(z,y,x,k==1)
        assert int(hx.sum())==(yb-ya)*(xb-xa)
        assert hx[257:].sum()==0 and (k==1 or hx[256]==0)
        corners=[]
        for xx in (0,src.width-512):
            for yy in (0,src.height-512):
                q=src.read(1,window=((yy,yy+512),(xx,xx+512)))
                corners.append([int(q.min()),int(q.max()),float((q==0).mean())])
        summary=dict(file=paths[k].name,transform=list(m)[:6],shape=src.shape,
                     nodata=src.nodata,mask=[v.name for v in src.mask_flag_enums[0]],
                     crop_yxyx=[ya,xa,yb,xb],hist=hx[:257].tolist(),corners=corners,
                     flags=sum(np.bincount(z.ravel(),minlength=16) for z in np.array_split(result,160)).tolist())
        print('scanned',paths[k].name,result.shape,int(hx.sum()),summary['flags'],flush=True)
        return result,summary

def main():
    with rio.Env(GDAL_CACHEMAX=650000000,PROJ_NETWORK='OFF'), ThreadPoolExecutor(max_workers=3) as pool:
        data=list(pool.map(scan,range(4)))
    with open('metadata.json','w') as f:
        json.dump([dict(shape=grid.shape,transform=list(grid.transform)[:6])]+[x[1] for x in data],f,indent=1);f.write('\n')
    union=data[0][0]
    for f,_ in data[1:]:union|=f
    np.save('tmp/flags.npy',union)
    print('union',hashlib.sha256(union).hexdigest(),flush=True)
if __name__=='__main__':main()
