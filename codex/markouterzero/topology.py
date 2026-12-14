from census import *
from scipy import ndimage as ndi
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
import rasterio
points={'A':(91.69855,-36.57203),'B':(91.33182,-36.68881)}
def coords(ds):
    return {name:ds.index(*pt) for name,pt in points.items()}
def tcounts():
    return np.loadtxt('tiles.csv',delimiter=',',skiprows=1,dtype='i8')[:,1:]
def interior(tilelabels,z,tot):
    for u,v in ((tilelabels,z),(tilelabels.T,z.T)):
        edge(u[1:],v[:-1],tot)
        edge(u[:-1],v[1:],tot)
def edge(labels,values,tot):
    keep=(labels!=0)&(values!=0)
    l=labels[keep]-1
    if not l.size:return
    v=values[keep]
    cap=len(tot)
    def add(col,which):tot[:,col]+=np.bincount(l[which],minlength=cap)
    add(1,v==256)
    add(2,v==257)
    add(3,v<256)
    add(4,v<=5)
    add(5,v<15)
    add(6,(v>=250)&(v<256))
    pos=v<256
    tot[:,7]+=np.bincount(l[pos],weights=v[pos],minlength=cap).astype(np.int64)
def joint(l,r,pairs):
    m=(l!=0)&(r!=0)
    if not m.any():return
    ids=np.stack([l[m],r[m]],axis=1)
    pairs.append(np.unique(ids,axis=0))
def extrema(labels,stats,y,x):
    r,c=np.where(labels)
    ids=labels[r,c]-1
    rows,cols=labels.shape
    for idx,v in enumerate([r+y,c+x]):
        low=stats[:,8+2*idx];high=stats[:,9+2*idx]
        low[:]=10**7
        np.minimum.at(low,ids,v)
        np.maximum.at(high,ids,v)
def solve():
    a=Tiles(); counts=tcounts()
    with rasterio.open(dhj) as ds:pts=coords(ds)
    at={};pairs=[];records=[];bottom={};right=None
    offset=0
    for k in np.flatnonzero(counts[:,0]):
        i,j=divmod(int(k),a.cols)
        y,x=T*i,T*j
        h,w=min(T,a.h-y),min(T,a.w-x)
        z=a.get(k)[:h,:w]
        if counts[k,0]==w*h:
            labels=np.ones((h,w),dtype=np.int32)
            stats=np.zeros((1,12),dtype=np.int64)
            stats[0,0]=h*w
            stats[0,8:]=[y,y+h-1,x,x+w-1]
        else:
            labels,n=ndi.label(z==0)
            stats=np.zeros((n,12),dtype=np.int64)
            stats[:,0]=np.bincount(labels.ravel())[1:]
            interior(labels,z,stats)
            extrema(labels,stats,y,x)
        for name,(r,c) in pts.items():
            if y<=r<y+h and x<=c<x+w:
                node=labels[r-y,c-x]
                assert node>0
                at[name]=int(node)+offset-1
        edge(labels[0,:],a.get(k-a.cols)[-1,:w] if y else np.full(w,257),stats)
        edge(labels[-1,:],a.get(k+a.cols)[0,:w] if y+h<a.h else np.full(w,257),stats)
        edge(labels[:,0],a.get(k-1)[:h,-1] if x else np.full(h,257),stats)
        edge(labels[:,-1],a.get(k+1)[:h,0] if x+w<a.w else np.full(h,257),stats)
        if offset:labels[labels>0]+=offset
        if i and counts[k-a.cols,0]:joint(labels[0,:],bottom[j],pairs)
        if j and counts[k-1,0]:joint(labels[:,0],right,pairs)
        bottom[j]=labels[-1].copy();right=labels[:,-1].copy()
        records.append(stats)
        offset+=len(stats)
    edges=np.concatenate(pairs)-1
    matrix=coo_matrix((np.ones(len(edges),dtype='u1'),edges.T),shape=(offset,offset))
    n,ids=connected_components(matrix,directed=False)
    data=np.concatenate(records)
    merged=np.zeros((n,data.shape[1]),dtype='i8')
    for col in range(8):merged[:,col]=np.bincount(ids,weights=data[:,col],minlength=n)
    for col in (8,10):
        merged[:,col]=10**7
        np.minimum.at(merged[:,col],ids,data[:,col])
        np.maximum.at(merged[:,col+1],ids,data[:,col+1])
    total=merged.sum(axis=0)
    assert total[0]==counts[:,0].sum() and total[1]==310440 and total[3]==1630062
    assert total[4]==np.loadtxt('hist.csv',delimiter=',',skiprows=1,dtype='i8')[1:6,2].sum()
    isext=(merged[:,1]+merged[:,2])>0
    labels={name:int(ids[index]) for name,index in at.items()}
    print('Components',len(merged),'exterior',isext.sum(),'exterior zero pixels',merged[isext,0].sum())
    print('Targets',{name:merged[k].tolist() for name,k in labels.items()})
    np.save('components.npy',merged)
    save('members.csv',[dict(name=name,component=k) for name,k in labels.items()])
if __name__=='__main__':solve()
