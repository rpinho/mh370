import numpy as np, ctypes as ct, csv
from pyproj import Geod
geo=Geod(ellps='WGS84')
lib=ct.CDLL('./tmp/edge.so')
I,P=ct.c_int,ct.c_void_p
for f,args,ret in [('create',[I,I],P),('feed',[P,P,I],None),('finish',[P],None),('histogram',[P,P],None),('lookup',[P,P,P,I,P,P],None)]:
    fn=getattr(lib,f);fn.argtypes=args;fn.restype=ret

class Labels:
    def __init__(self,h,w):
        self.p=lib.create(w,h);self.h=h;self.w=w;self.n=0
    def __del__(self):lib.finish(self.p)
    def feed(self,t):
        a=np.ascontiguousarray(t,dtype='uint16')
        assert a.shape[1]==self.w and self.n+len(a)<=self.h
        lib.feed(self.p,a.ctypes.data,len(a));self.n+=len(a)
    def hist(self):
        a=np.empty(65536,'int64')
        lib.histogram(self.p,a.ctypes.data)
        assert a.sum()==self.w*self.h
        return a
    def lookup(self,y,x):
        y,x=[np.ascontiguousarray(t,dtype='int32')for t in (y,x)]
        assert y.shape==x.shape and self.h==self.n and 0<=y.min() and y.max()<self.h
        assert 0<=x.min() and x.max()<self.w
        u,v=np.empty_like(y),np.empty_like(y)
        lib.lookup(self.p,y.ctypes.data,x.ctypes.data,y.size,u.ctypes.data,v.ctypes.data)
        return u,v # 0 positive, 1 exterior, >1 interior label

def save(name,header,rows):
    with open(name+'.csv','w')as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(header.split())
        for row in rows:w.writerow([round(float(t),8)if isinstance(t,(float,np.floating))else t for t in row])
def read(path):return list(csv.DictReader(open(path+'.csv')))

def runs(z):
    # Consecutive true samples on the same row, row wrap forbidden
    pad=np.pad(z,((0,0),(1,1)))
    i,j=np.where(pad[:,1:]&~pad[:,:-1])
    u,k=np.where(pad[:,:-1]&~pad[:,1:])
    assert np.array_equal(i,u)
    return i,j,k

def spans(z,valid,windows):
    # windows contains inclusive first and exclusive last indices per strip
    assert np.all(windows[:,1]>windows[:,0]) and windows.min()>=0 and windows.max()<=z.shape[1]
    def counts(a):
        s=np.pad(np.cumsum(a,axis=1,dtype='int32'),((0,0),(1,0)))
        return s[:,windows[:,1]]-s[:,windows[:,0]]
    n=counts(valid)
    eligible=n==np.diff(windows,axis=1).ravel()
    missing=counts(z&valid)
    return np.array([eligible.size,eligible.sum(),((n>0)&~eligible).sum(),
                     (eligible&(missing>0)).sum(),(eligible&(missing==n)).sum()])
def masks(x,half=1/32):
    line=np.abs((x+.5)%1-.5)<half
    mid=np.abs(x%1-.5)<half
    q=np.abs(x%.5-.25)<half
    return line,mid,q,~(line|mid|q)
