import numpy as np,zlib,functools,csv
from archive import dhj
from PIL import Image
from pathlib import Path
Image.MAX_IMAGE_PIXELS=None
T=512
def save(path,rows):
    with open(path,'w') as f:
        w=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
        w.writeheader()
        for r in rows:w.writerow({k:round(float(v),6) if isinstance(v,(float,np.floating)) else v for k,v in r.items()})
def classes(z):
    return ((z>0).astype('u1')+(z==256))
def hist(z):
    counts=np.bincount(z.ravel(),minlength=257)
    assert len(counts)==257
    return counts
def analyze(z):
    h=hist(z)
    c=classes(z)
    pair=np.zeros((3,3),dtype='i8')
    adj=np.zeros((3,257),dtype='i8')
    if h.max()==z.size:
        kind=int(c[0,0]);code=h.argmax()
        pair[kind,kind]=2*z.size-sum(z.shape)
        adj[kind,code]=2*pair[kind,kind]
    else:
        for view in (z,z.T):
            link(view[:-1],view[1:],pair,adj)
    return h,pair,adj
def link(x,y,pair,adj):
    a=classes(x);b=classes(y)
    pair+=np.bincount((3*a+b).ravel(),minlength=9).reshape(3,3)
    for q,v in ((a,y),(b,x)):
        adj+=np.bincount((q.astype('u2')*257+v).ravel(),minlength=771).reshape(3,257)

class Tiles:
    def __init__(self):
        with Image.open(dhj) as im:
            self.w,self.h=im.size
            tag=im.tag_v2
            assert (tag[259],tag[317],tag[322],tag[323],tag[42113],tag[262])==(8,1,512,512,'256',1)
            self.off,self.size=tag[324],tag[325]
        self.cols=(self.w+511)//512
        self.data=dhj.read_bytes()
        self.memo={}
    def raw(self,k):
        i=self.off[k]
        return self.data[i:i+self.size[k]]
    @functools.lru_cache(maxsize=128)
    def get(self,k):
        b=self.raw(k)
        if b in self.memo:return self.memo[b]
        a=np.frombuffer(zlib.decompress(b),dtype='<u2').reshape(T,T)
        if len(b)<1200 and np.ptp(a)==0:self.memo[b]=a
        return a
    def window(self,i,j,r):
        z=np.full((2*r+1,2*r+1),257,dtype='u2')
        for ti in range(max(i-r,0)//T,min(i+r,self.h-1)//T+1):
            for tj in range(max(j-r,0)//T,min(j+r,self.w-1)//T+1):
                a=self.get(self.cols*ti+tj)
                y,x=ti*T,tj*T
                y0,y1=max(y,i-r),min(y+T,i+r+1,self.h)
                x0,x1=max(x,j-r),min(x+T,j+r+1,self.w)
                z[y0-i+r:y1-i+r,x0-j+r:x1-j+r]=a[y0-y:y1-y,x0-x:x1-x]
        return z
def census():
    a=Tiles()
    H=np.zeros(257,'i8');P=np.zeros((3,3),'i8');D=np.zeros((3,257),'i8')
    tiles=[];edge={};memo={};seams=np.zeros((3,3),'i8')
    for k in range(len(a.off)):
        i,j=divmod(k,a.cols)
        z=a.get(k)[:min(T,a.h-i*T),:min(T,a.w-j*T)]
        key=(a.raw(k),z.shape) if a.size[k]<1200 else None
        if key is not None and key in memo:h,p,d=memo[key]
        else:
            h,p,d=analyze(z)
            if key is not None:memo[key]=(h,p,d)
        H+=h;P+=p;D+=d
        tiles.append([h[0],int(h.sum()-h[0]-h[256]),h[256]])
        if i:link(edge[j],z[0,:],seams,D)
        if j:link(left,z[:,0],seams,D)
        edge[j]=z[-1,:].copy(); left=z[:,-1].copy()
    assert H.sum()==a.h*a.w
    rows=[dict(tile=k,zero=r[0],positive=r[1],missing=r[2]) for k,r in enumerate(tiles)]
    save('tiles.csv',rows)
    save('hist.csv',[dict(code=k,count=H[k],next_zero=D[0,k],next_positive=D[1,k],next_missing=D[2,k]) for k in range(257)])
    P+=seams
    assert P.sum()==2*a.h*a.w-a.h-a.w and D.sum()==2*P.sum()
    for i in range(3):
        assert D[i].sum()==P[i,:].sum()+P[:,i].sum()
    save('adj.csv',[dict(source=i,dest=j,pairs=P[i,j],seam=seams[i,j]) for i in range(3) for j in range(3)])
    print('Zeros, positive, missing',np.array(tiles).sum(axis=0),'adjacency',P)
if __name__=='__main__':census()
