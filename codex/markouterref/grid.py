import numpy as np, rasterio as rio
from ctypes import CDLL,c_int,c_void_p
from scipy import ndimage as ndi
from pathlib import Path
import struct,zlib,json
paths=[line.split()[1] for line in open('SHA256SUMS')]
X,Y=85.,32.6
dx,dy=.0006,.0005
H,W=15200,19000
cell=CDLL('./tmp/tile.so')
I,P=c_int,c_void_p
cell.mark.argtypes=[P,I,I,I,I,I,P,P,I,I,I,I,P,I]
cell.mark.restype=None
def overlap(left,step,n,origin,res):
    q=(left-origin+np.arange(n+1)*step)/res
    return np.floor(q[:-1]-1e-6).astype('i4'),np.ceil(q[1:]+1e-6).astype('i4')
def clip(pair,a,b):
    x,y=pair
    i=y.searchsorted(a,side='right')
    j=x.searchsorted(b)
    return i,np.stack((x[i:j],y[i:j])).astype('i4')
def mark(arr,shape,offset,ys,xs,f,constant=-1):
    h,w=shape;y,x=offset
    i,yr=clip(ys,y,y+h)
    j,xr=clip(xs,x,x+w)
    if xr.shape[1]==0 or yr.shape[1]==0:return
    assert h<=arr.shape[0] and w<=arr.shape[1] and arr.flags.c_contiguous and arr.dtype in ('uint8','uint16')
    assert f.dtype==np.uint8 and f.flags.c_contiguous
    out=f.ctypes.data+i*f.shape[1]+j
    cell.mark(arr.ctypes.data,arr.itemsize,arr.shape[1],h,w,constant,yr.ctypes.data,xr.ctypes.data,
              yr.shape[1],xr.shape[1],y,x,int(out),f.shape[1])
def tags(f):
    head=struct.unpack('<HHHHQ',f.read(16))
    assert head[:4]==(18761,43,8,0)
    f.seek(head[4]);n=int.from_bytes(f.read(8),'little')
    return {a:(b,c,d) for a,b,c,d in struct.iter_unpack('<HHQQ',f.read(20*n))}
def readtiles(f,h,w):
    g=tags(f)
    for k,v in [(256,w),(257,h),(259,8),(277,1),(317,1),(322,512),(323,512)]:
        assert g[k][1:]==(1,v)
    dt={8:np.dtype('u1'),16:np.dtype('<u2')}[g[258][2]]
    def read(k):
        b,c,d=g[k]
        f.seek(d)
        return np.fromfile(f,{4:'<u4',16:'<u8'}[b],c)
    offsets,sizes=read(324),read(325)
    cols=(w+511)//512
    assert len(offsets)==len(sizes)==cols*((h+511)//512)
    assert sizes.min()>0
    cache={}
    for k,(pos,size) in enumerate(zip(offsets,sizes)):
        i,j=divmod(k,cols)
        f.seek(int(pos)); raw=f.read(int(size))
        if raw in cache:arr,constant=cache[raw]
        else:
            data=zlib.decompress(raw)
            arr=np.frombuffer(data,dt).reshape(512,512)
            constant=-1
            if size<=600:
                if arr.min()==arr.max():constant=int(arr[0,0])
                if len(cache)<64:cache[raw]=(arr,constant)
        yield arr,(min(512,h-512*i),min(512,w-512*j)),(512*i,512*j),constant
def combine(result,f,ys,xs,h,w,dhj):
    inside_x=(xs[0]>=0)&(xs[1]<=w)
    inside_y=(ys[0]>=0)&(ys[1]<=h)
    for i in range(0,len(f),128):
        r=f[i:i+128]
        inside=inside_x[None,:]&inside_y[i:i+128,None]
        v=(r&1)|(((r==1)&inside).astype('u1')<<1)
        if dhj:
            v|=(((r&5)>0).astype('u1')<<2)|(((r>0)&((r&2)==0)&inside).astype('u1')<<3)
        else:v|=v<<2
        result[i:i+len(r)]|=v
def exterior(labels):
    return np.unique(np.concatenate([labels[0],labels[-1],labels[:,0],labels[:,-1]]))
def witnesses(mask):
    # Zero padding makes the chessboard depth local even for a solid rectangle.
    z=ndi.distance_transform_cdt(np.pad(mask,1),metric='chessboard')[1:-1,1:-1]
    return z
