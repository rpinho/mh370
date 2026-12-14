from grid import *
from regions import write
import csv,sys
from contextlib import ExitStack
def templates(div=12):
    rows=[]
    # Farthest-corner distance bounded by 95 and 112 km/degree.
    for i in range(div):
        for j in range(div):
            must=[]
            for di in range(-2,3):
                for dj in range(-2,3):
                    a=max(abs(di+1-i/div),abs(di-(i+1)/div))
                    b=max(abs(dj+1-j/div),abs(dj-(j+1)/div))
                    if np.hypot(a*dy*112000,b*dx*95000)<119.99:must.append((di,dj))
            assert (0,0) in must
            rows.append(tuple(must))
    return list(sorted(set(rows)))
def extra(mode):
    ctx=templates()
    f=np.load('tmp/union.npy',mmap_mode='r')
    mask=np.empty_like(f,dtype='u1')
    off=1 if mode=='base' else 4
    np.bitwise_and(f,off,out=mask)
    np.equal(mask,0,out=mask)
    label=np.empty(mask.shape,'i4')
    n=ndi.label(mask,output=label)
    edge=set(exterior(label))
    assert len(edge)==1
    y0,x0=4513,12786
    np.save('tmp/'+mode+'margin',label[y0-100:y0+101,x0-100:x0+101]==next(iter(edge)))
    old={int(i['component']) for i in csv.DictReader(open(mode+'_test.csv'))}
    with rio.open(paths[0]) as d:l,b,r,t=d.bounds
    out=[]
    for k,box in enumerate(ndi.find_objects(label),1):
        if k in edge or k in old:continue
        v=(label[box]==k)
        if v.sum()<min(map(len,ctx)):continue
        valid=np.zeros_like(v)
        padded=np.pad(v,2)
        for must in ctx:
            a=v.copy()
            for i,j in must:
                a&=padded[i+2:i+2+len(v),j+2:j+2+v.shape[1]]
            valid|=a
        y,x=np.where(valid)
        if not len(y):continue
        row,col=box[0].start+y,box[1].start+x
        lon=X+(col+.5)*dx;lat=-Y-(row+.5)*dy
        far=np.hypot(np.maximum(np.maximum(l-lon,lon-r),0)*95000,np.maximum(np.maximum(b-lat,lat-t),0)*112000)
        for i in np.where(far>=79.)[0]:
            out.append(dict(component=k,y=row[i],x=col[i],lon=round(lon[i],8),lat=round(lat[i],8)))
    print(mode,'templates',len(ctx),'minimum compulsory cells',min(map(len,ctx)),'extra sites',len(out))
    if not out:return
    np.bitwise_and(f,2*off,out=mask)
    np.equal(mask,0,out=mask)
    ndi.label(mask,np.ones((3,3)),output=label)
    edge=set(exterior(label))
    for r in out:
        z=label[r['y'],r['x']]
        r.update(outer=z,enclosed=int(z not in edge))
    write(mode+'_extra',out)
if __name__=='__main__':extra(sys.argv[1])
