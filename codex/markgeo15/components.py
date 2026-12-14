import ctypes as c
import numpy as np

lib=c.CDLL('./tmp/runs.so')
I,P=c.c_int,c.c_void_p
lib.start.argtypes=[I,I,I,I,P]
lib.start.restype=P
lib.feed.argtypes=[P,P,I]
lib.feed.restype=I
lib.finish.argtypes=[P,P]
lib.finish.restype=I

def labels(shape,blocks,sites):
    h,w=shape
    assert sites.dtype==np.int32 and sites.flags.c_contiguous and len(sites)<31
    ll=[lib.start(w,h,d,len(sites),sites.ctypes.data) for d in (0,1)]
    rows=0
    for b in blocks:
        assert b.shape[1]==w and b.dtype==np.uint8 and b.flags.c_contiguous
        rows+=len(b)
        assert rows<=h
        sizes=[lib.feed(l,b.ctypes.data,len(b)) for l in ll]
    assert rows==h
    for l,m in zip(ll,sizes):
        a=np.empty((m,8))
        n=lib.finish(l,a.ctypes.data)
        yield a[:n]
