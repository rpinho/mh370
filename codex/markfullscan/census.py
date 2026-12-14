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
    blank=(flags&(1<<shift))==0
    full=(flags&(2<<shift))!=0
    assert not (blank&full).any()
    possible=disk_filter(blank,reject,1)
    # A partial southeast domain cell could shorten the external gap.
    # Force the whole last row and column into the unknown exterior zone.
    strict=blank.copy()
    strict[-1]=False;strict[:,-1]=False
    definite=disk_filter(strict,test,0)
    assert not np.any(definite&~possible)
    print(name,'candidate cells',possible.sum(),'witnesses',definite.sum(),flush=True)
    inner,outer=components(blank,full)
    print(name,'components',inner.max(),outer.max(),flush=True)
    atedge=rim(inner);maybeedge=rim(outer)
    eligible=runs(possible,inner)
    cert=runs(definite,inner)
    del possible,definite
    ids,n,b,p=summarize(eligible)
    assert ids.min()>0
    source=np.zeros(len(atedge),'i8')
    cids,cn,_,cp=summarize(cert)
    source[cids]=cn
    assert (ids[np.searchsorted(ids,cids)]==cids).all()
    p[np.searchsorted(ids,cids)]=cp
    outerids=outer[tuple(p.T)]
    assert np.all(outerids>0)
    state=np.where(atedge[ids],2,np.where(maybeedge[outerids],1,0))
    state_all=np.full(len(atedge),-1,'i1');state_all[ids]=state
    print(name, 'state components',np.bincount(state,minlength=3),flush=True)
    result=dict(hash=hashlib.sha256(flags).hexdigest(),blank=int(blank.sum()),complete=int(full.sum()),
                inner_components=int(inner.max()),outer_components=int(outer.max()),shape=list(blank.shape),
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
