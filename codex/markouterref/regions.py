from grid import *
import csv,sys,hashlib
def write(name,rows):
    with open(name+'.csv','w') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader();w.writerows(rows)
def outside(lon,south):
    # Metric lower bound from grid center to GP bounding rectangle.
    l,b,r,t=info
    return np.hypot(83000*np.maximum(0,np.maximum(l-lon,lon-r)),109000*np.maximum(0,np.maximum(south+b,-t-south)))
def regions(mode):
    shift=0 if mode=='base' else 2
    flags=np.load('tmp/union.npy',mmap_mode='r')
    assert hashlib.sha256(flags).hexdigest()==json.load(open('metadata.json'))['hash']
    workspace=np.empty(flags.shape,dtype=np.int32)
    avail=np.empty(flags.shape,dtype='u1')
    def label(bit,structure):
        np.bitwise_and(flags,bit<<shift,out=avail)
        np.equal(avail,0,out=avail)
        n=ndi.label(avail,structure,output=workspace)
        return n,set(exterior(workspace))
    n,edge=label(1,None)
    print(mode,'inner',n,'edge',len(edge),flush=True)
    candidates=[]
    outside3=0
    for cid,box in enumerate(ndi.find_objects(workspace),1):
        if cid in edge or box is None:continue
        yy,xx=box
        if min(yy.stop-yy.start,xx.stop-xx.start)<3:continue
        s=workspace[box]
        assert s.size<8000000
        mask=s==cid
        if mask.sum()<9:continue
        depth=witnesses(mask)
        if depth.max()<2:continue
        v,u=np.where(depth>=2)
        y=v+yy.start
        x=u+xx.start
        lon=X+(x+.5)*dx;south=Y+(y+.5)*dy
        gap=outside(lon,south)
        eligible=gap>120.1
        if not eligible.any():continue
        outside3+=1
        # Among deepest square centers choose greatest Euclidean depth.
        z=ndi.distance_transform_edt(np.pad(mask,1),sampling=(dy*109000,dx*83000))[v+1,u+1]
        best=np.where(eligible,depth[v,u]*1.e7+z,-1).argmax()
        i=best
        candidates.append(dict(component=cid,y=int(y[i]),x=int(x[i]),lon=round(lon[i],8),
            lat=round(-south[i],8),cells=int(mask.sum()),depth=int(depth[v[i],u[i]]),gp_m=round(gap[i],3)))
    del mask,s
    m,outer_edge=label(2,np.ones((3,3),'u1'))
    for c in candidates:
        oid=int(workspace[c['y'],c['x']])
        assert oid>0
        c.update(outer=oid,enclosed=int(oid not in outer_edge))
    print(mode,'outer',m,'edge',len(outer_edge),'3x3',outside3,
          '5x5',sum(i['depth']>=3 for i in candidates),'enclosed',sum(i['enclosed'] for i in candidates))
    write(mode+'_test',candidates)
if __name__=='__main__':
    with rio.open(paths[0]) as ds:info=ds.bounds
    regions(sys.argv[1])
