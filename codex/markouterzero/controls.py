from topology import *
rng=np.random.default_rng(274701)
N=4096
R=28
def centers(a,counts,cls,mixed):
    use=counts[:,cls].copy()
    if mixed:use[(counts>0).sum(axis=1)<2]=0
    draws=np.bincount(np.searchsorted(np.cumsum(use),rng.integers(use.sum(),size=N),side='right'))
    for k in np.flatnonzero(draws):
        i,j=divmod(int(k),a.cols)
        h,w=min(T,a.h-i*T),min(T,a.w-j*T)
        ids=rng.integers(use[k],size=draws[k])
        if use[k]!=w*h:
            match=classes(a.get(k)[:h,:w])==cls
            assert match.sum()==use[k]
            ids=np.flatnonzero(match)[ids]
        for p in ids:yield i*T+p//w,j*T+p%w
def local(a,site):
    with rasterio.open(dhj) as ds:
        i,j=coords(ds)[site]
    for r,c in rng.integers(-450,451,(N,2)):
        yield i+r,j+c
def stat(a,pts,label,cls=None):
    out=[]
    for i,j in pts:
        z=a.window(i,j,R)
        v=z[R,R]
        if cls is not None:assert classes(np.array([v]))[0]==cls
        z=z[z<=256]
        pos=z[(z>0)&(z<256)]
        out.append([v, np.all(z==v), len(pos),len(z), np.sum(z==0),np.sum(z==256), int(len(pos)>0), len(np.unique(pos)), np.std(pos) if len(pos)>0 else 0])
    t=np.array(out)
    assert len(t)==N
    good=t[:,6]>0
    return dict(group=label,n=len(t),center0=np.sum(t[:,0]==0),center256=np.sum(t[:,0]==256),
        constant=int(t[:,1].sum()),anypos=good.sum(),anyzero=np.sum(t[:,4]>0),any256=np.sum(t[:,5]>0),
        mean_fracpos=np.mean(t[:,2]/t[:,3]),median_positive_levels=np.median(t[good,7]) if good.any() else '',
        median_positive_std=np.median(t[good,8]) if good.any() else '')
def ambiguous():
    # Illustrative structured nulls, neither intended to emulate DHJ processing.
    # A positive return masked off at an edge and resampled before quantization
    # can have the same dark contours as a clipped observation.
    results=[]
    y,x=np.indices((81,81))
    for k in range(4096):
        dist=np.hypot(x-40,y-40)
        radius=rng.uniform(16,28)
        base=rng.uniform(80,145)
        rough=ndi.gaussian_filter(rng.normal(size=x.shape),1)*4
        terrain=base+rough
        masked=np.where(dist<=radius,0.,terrain)
        gradual=ndi.gaussian_filter(masked,rng.uniform(1,4))
        clipped=np.minimum(terrain,(dist-radius)*rng.uniform(2,10)+rough)
        for name,values in [('mask',masked),('smoothed_mask',gradual),('floor_clip',clipped)]:
            b=np.rint(np.clip(values,0,255)).astype('u2')
            p=ndi.binary_dilation(b==0)&(b!=0)
            assert b[40,40]==0 and p.any()
            results.append((name,np.median(b[p])))
    out=[]
    for key in ('mask','smoothed_mask','floor_clip'):
        v=np.array([x[1] for x in results if x[0]==key])
        out.append(dict(model=key,n=len(v),median=np.median(v),medians_le14=(v<=14).sum(),medians_ge80=(v>=80).sum()))
    save('structured.csv',out)
if __name__=='__main__':
    a=Tiles()
    counts=tcounts()
    rows=[stat(a,centers(a,counts,c,m),kind+suffix,c) for m,suffix in [(False,'_all'),(True,'_mixed')] for c,kind in enumerate(['zero','positive','missing'])]
    rows.extend(stat(a,local(a,k),k+'_local') for k in points)
    save('controls.csv',rows)
    ambiguous()
    print('8 x 4096 patch controls and 3 x 4096 structured controls')
