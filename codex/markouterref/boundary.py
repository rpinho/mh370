from native import *
def audit(mode,radius):
    cy,cx=4513,12786
    x=X+(cx+.5)*dx
    y=Y+(cy+.5)*dy
    l,r=x-radius*dx,x+radius*dx
    u,b=y-radius*dy,y+radius*dy
    tiles=[];xe=[l,r];ye=[u,b]
    for k,path in enumerate(paths):
        with rio.open(path) as ds:
            t=ds.transform
            i0=max(0,int(np.floor((l-t.c)/t.a)))
            i1=min(ds.width,int(np.ceil((r-t.c)/t.a)))
            j0=max(0,int(np.floor((-u-t.f)/t.e)))
            j1=min(ds.height,int(np.ceil((-b-t.f)/t.e)))
            if i1<=i0 or j1<=j0: continue
            z=ds.read(1,window=((j0,j1),(i0,i1)))
            present=(z!=256)&((z!=0)|((mode=='alt') and k==1))
            xx=t.c+np.arange(i0,i1+1)*t.a; yy=-t.f-np.arange(j0,j1+1)*t.e
            xe.extend(xx[(xx>l)&(xx<r)])
            ye.extend(yy[(yy>u)&(yy<b)])
            tiles.append((present,xx,yy))
    ex=np.unique(xe);ey=np.unique(ye)
    mx=(ex[1:]+ex[:-1])*.5;my=(ey[1:]+ey[:-1])*.5
    assert min(np.diff(ex).min(),np.diff(ey).min())>1e-11
    blank=np.ones((len(my),len(mx)),bool)
    for z,xx,yy in tiles:
        a=xx.searchsorted(mx)-1;c=yy.searchsorted(my)-1
        active=(a>=0)&(a<z.shape[1])
        activey=(c>=0)&(c<z.shape[0])
        blank[np.ix_(activey,active)]&=~z[np.ix_(c[activey],a[active])]
    i,j=ey.searchsorted(y)-1,ex.searchsorted(x)-1
    d=np.load('tmp/'+mode+'margin.npy')
    px=np.floor((mx-X)/dx).astype(int)-cx+100
    py=np.floor((my-Y)/dy).astype(int)-cy+100
    init=ndi.label(blank,np.ones((3,3)))[0]
    key=init[i,j]
    assert key
    enclosed=key not in exterior(init)
    connected=init==key
    touches=(connected&d[np.ix_(py,px)]).any()
    del init
    direct=ndi.label(blank)[0]
    reached=((direct==direct[i,j])&d[np.ix_(py,px)]).any()
    print(mode,radius,blank.shape,'8-enclosed',enclosed,'8-exterior',bool(touches),'4-exterior',bool(reached))
    assert not (enclosed and touches)
    return enclosed or reached
if __name__=='__main__':
    for mode in ['base','alt']:
        for radius in [15,35,65,95]:
            if audit(mode,radius): break
