from source import *
import warnings
R=22;Y=11
def wid(k):return 69+5*(k%9)
def sid(k):return 33+2*(k//9)
def neigh(k):return [j for j in range(45) if abs(j//9-k//9)<=1 and abs(j%9-k%9)<=1 and j!=k]
def tile(v):return v.reshape(len(v),5,48,9,120).transpose(0,1,3,2,4).reshape(len(v),45,-1)
def write(name,rows):
    with open(name+'.csv','w')as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n');w.writeheader()
        for r in rows:w.writerow({k:f'{v:.9f}' if isinstance(v,(np.floating,float)) else v for k,v in r.items()})
def valid(a):return a[np.isfinite(a)]
def rank(a,v):
    if not np.isfinite(v):return 'NA'
    return int(1+(a>v).sum())
def ties(a,v):return int((a==v).sum())
def metric(x,n,cut):
    eligible=np.isfinite(x)&(n>=cut*5760)
    usable=np.where(eligible&(eligible.sum(0)>=16),x,np.nan)
    l=np.full_like(x,np.nan);z=l.copy();top=l.copy()
    for i in range(len(x)):
        train=np.delete(usable,i,axis=0)
        l[i]=np.log(usable[i]/np.nanmedian(train,axis=0))
        z[i]=(usable[i]-np.nanmean(train,axis=0))/np.nanstd(train,ddof=1,axis=0)
        top[i]=np.where(np.isfinite(usable[i]),1-(train>usable[i]).sum(0)/np.isfinite(train).sum(0),np.nan)
    return l,z,top,usable
def compact(l):
    d=np.full_like(l,np.nan)
    for k in range(45):
        nb=neigh(k)
        if len(nb)==8:d[...,k]=l[...,k]-np.median(l[...,nb],axis=-1)
    return d
def pct(x):return 100*np.expm1(x)
def detailed(m,n,cut,label,allrows,years,rows):
    l,z,top,usable=metric(m,n,cut);d=compact(l)
    for i in range(len(l)):
        near=valid(l[i,neigh(R)])
        far=valid(np.delete(l[i],neigh(R)+[R]))
        desc=dict(version=label,cut=cut,year=2003+i,eligible=len(valid(l[i])),reference_mean=usable[i,R],temporal_rank=rank(usable[:,R],usable[i,R]),temporal_n=len(valid(usable[:,R])),pct=pct(l[i,R]),z=z[i,R],inc_rank=rank(l[i],l[i,R]),z_rank=rank(z[i],z[i,R]),percentile_rank=rank(top[i],top[i,R]),ties=ties(top[i],top[i,R]),firsts=ties(top[i],1.),above_median=int((l[i]>0).sum()),near_n=len(near),near_pct=pct(np.median(near)),far_n=len(far),far_pct=pct(np.median(far)),compact_pct=pct(d[i,R]),compact_rank=rank(d[i],d[i,R]),compact_n=len(valid(d[i])),compact_time_rank=rank(d[:,R],d[i,R]),compact_time_n=len(valid(d[:,R])),compact_pool_rank=rank(d,d[i,R]),compact_pool_n=len(valid(d)))
        if i==Y:rows.append(desc)
        if cut==.5 and label=='full':
            years.append(desc)
            for k in range(45):
                allrows.append(dict(id=k,west=wid(k),north_degS=sid(k),year=2003+i,processing=version(2003+i),valid=n[i,k],mean=m[i,k],N=len(valid(usable[:,k])),temporal_rank=rank(usable[:,k],usable[i,k]),pct=pct(l[i,k]),z=z[i,k],compact_pct=pct(d[i,k])))
def matched(v):
    train=np.delete(v,Y,axis=0)
    med=np.nanmedian(train,axis=0)
    ok=np.isfinite(v[Y])&(np.isfinite(train).sum(0)>=15)
    n=ok.sum(1)
    a,b=[np.nanmean(np.where(ok,g,np.nan),axis=1)for g in (v[Y],med)]
    l=np.where(n>=2880,np.log(a/b),np.nan)
    d=compact(l)
    return [dict(id=k,west=wid(k),north_degS=sid(k),n=n[k],mean=a[k],matched_med_mean=b[k],pct=pct(l[k]),rank=rank(l,l[k]),eligible=len(valid(l)),compact_pct=pct(d[k]),compact_rank=rank(d,d[k]),compact_n=len(valid(d)))for k in range(45)]
def main():
    v=tile(np.stack([calc(y,d)for y,d in tasks()]))
    m=np.nanmean(v,axis=2);n=np.isfinite(v).sum(2)
    assert np.array_equal(n[10:12,R],[5688,5743]);np.testing.assert_allclose(m[10:12,R],[57.250432912,90.832293240],atol=1e-8)
    allrows=[];summary=[];years=[]
    for stop,tag in [(22,'full'),(18,'exact')]:
        for cut in [0,.25,.5,.75,.9,.95]:detailed(m[:stop],n[:stop],cut,tag,allrows,years,summary)
    write('summary',summary);write('years',years);write('boxes',allrows);write('matched',matched(v))
if __name__=='__main__':
    with warnings.catch_warnings():
        warnings.simplefilter('ignore',RuntimeWarning)
        main()
