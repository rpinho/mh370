from screen import components,kernels,disk_filter
from paths import paths
from scan import Q
import numpy as np
import csv,json,hashlib
from pathlib import Path
import scipy.ndimage as ndi
classes=['enclosed','unresolved','boundary']
def rim(a):
    v=np.zeros(int(a.max())+1,bool)
    for z in [a[0],a[-1],a[:,0],a[:,-1]]:v[z]=1
    return v
def runs(mask,labels):
    # Each run belongs to a unique 4-component. Use half-open horizontal spans.
    z=[]
    for j,row in enumerate(mask):
        e=np.flatnonzero(np.diff(row,prepend=False,append=False))
        if len(e):
            a=e[::2];b=e[1::2]
            z.append(np.column_stack((labels[j,a],np.full_like(a,j),a,b)))
    out=np.vstack(z).astype('i4')
    return out[np.argsort(out[:,0],kind='stable')]
def summarize(z):
    ids,i=np.unique(z[:,0],return_index=True)
    count=np.add.reduceat(z[:,3].astype('i8')-z[:,2],i)
    x0=np.minimum.reduceat(z[:,2],i);x1=np.maximum.reduceat(z[:,3],i)
    y0=np.minimum.reduceat(z[:,1],i);y1=np.maximum.reduceat(z[:,1],i)+1
    # A representative center on the first longest interior row, for checking.
    w=z[:,3]-z[:,2]
    good=np.flatnonzero(w==np.repeat(np.maximum.reduceat(w,i),np.diff(np.r_[i,len(w)])))
    select=good[np.unique(z[good,0],return_index=True)[1]]
    pt=z[select]
    return ids,count,np.stack((y0,x0,y1,x1),1),np.column_stack([pt[:,1],(pt[:,2]+pt[:,3]-1)//2])

def census(name,flags,shift,info):
    dx,_,west,_,dy,north=info['transform']
    H,W=info['shape']
    reject,test=kernels(dx,-dy)
    from sparse import groups,lookup
    inn,atedge=groups(flags,1<<shift,False)
    outer,maybeedge=groups(flags,2<<shift,True)
    ni=len(atedge)-1;no=len(maybeedge)-1
    print(name,'components',ni,no,flush=True)
    # Skip the exterior only after constructing its explicit 4-connected path.
    # Connected 4-neighbors within each component are all its own cells.
    # Every row of both centered kernels overlaps the row above it.
    assert reject[len(reject)//2,len(reject)//2]
    assert all(ndi.label(z)[1]==1 for z in (reject,test))
    free=inn[~atedge[inn[:,0]]]
    eligible=[];cert=[]
    for k in np.unique(free[:,0]):
        q=free[free[:,0]==k]
        y,x=q[:,1].min(),q[:,2].min()
        h,w=q[:,1].max()+1-y,q[:,3].max()-x
        if h<reject.any(1).sum() or w<reject.any(0).sum():continue
        assert h*w.astype('i8')<200000000
        mask=np.zeros((h,w),bool)
        for _,v,a,b in q:mask[v-y,a-x:b-x]=True
        for kernel,target in [(reject,eligible),(test,cert)]:
            filt=disk_filter(mask,kernel,0)
            if not filt.any():break
            z=runs(filt,np.broadcast_to(np.int32(k),filt.shape))
            z[:,1]+=y;z[:,2:]+=x
            target.append(z)
    eligible=np.vstack(eligible)
    cert=np.vstack(cert)
    print(name,'qualified non-exterior spans',len(eligible),len(cert),flush=True)
    ids,n,b,p=summarize(eligible)
    assert ids.min()>0
    source=np.zeros(len(atedge),'i8')
    cids,cn,_,cp=summarize(cert)
    source[cids]=cn
    assert (ids[np.searchsorted(ids,cids)]==cids).all()
    p[np.searchsorted(ids,cids)]=cp
    outerids=lookup(outer,p)
    assert np.all(outerids>0)
    state=np.where(atedge[ids],2,np.where(maybeedge[outerids],1,0))
    state_all=np.full(len(atedge),-1,'i1');state_all[ids]=state
    print(name, 'state components',np.bincount(state,minlength=3),flush=True)
    result=dict(hash=hashlib.sha256(flags).hexdigest(),blank=int(sum(((z&(1<<shift))==0).sum()for z in np.array_split(flags,60))),complete=int(sum(((z&(2<<shift))!=0).sum()for z in np.array_split(flags,60))),exterior_labels=int(atedge.sum()),
                inner_components=ni,outer_components=no,shape=list(flags.shape),
                Q=Q,necessary_offsets=int(reject.sum()),sufficient_offsets=int(test.sum()))
    for tag,code in enumerate(classes):
        idx=np.flatnonzero(state==tag)
        v=eligible[state_all[eligible[:,0]]==tag]
        s=cert[state_all[cert[:,0]]==tag]
        np.savez_compressed(name+'_'+code+'.npz',possible=v,witness=s)
        result[code]=dict(components=len(idx),cells=int(n[idx].sum()),witness_components=int((source[ids[idx]]>0).sum()),
                          witness_cells=int(source[ids[idx]].sum()),outer_components=len(np.unique(outerids[idx])))
        with open(name+'_'+code+'.csv','w',newline='') as f:
            out=csv.writer(f,lineterminator='\n')
            out.writerow('component outer_component candidate_cells witness_cells row0 col0 row1 col1 test_row test_col test_lat test_lon'.split())
            for i in idx:
                row,col=p[i]
                yy=(Q*row+min(H,Q*(row+1)))/2
                xx=(Q*col+min(W,Q*(col+1)))/2
                out.writerow([ids[i],outerids[i],n[i],source[ids[i]],*b[i],row,col,'%.10f'%(north+dy*yy),'%.10f'%(west+dx*xx)])
    print(name,result,flush=True)
    return result
def main():
    info=json.load(open('metadata.json'))[0]
    flags=np.load('tmp/flags.npy',mmap_mode='r')
    result={}
    for k,name in [(0,'primary'),(2,'dhj0valid')]:
        result[name]=census(name,flags,k,info)
    with open('summary.json','w') as out:json.dump(result,out,indent=2);out.write('\n')
if __name__=='__main__':main()
