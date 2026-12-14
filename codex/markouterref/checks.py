from native import *
def verify(ds,center,alt):
    x,y=center
    # Opposite bound from nearest active native centers alone. Projected
    # straight segments bound surface distances from above on this crop.
    up=np.maximum(scale(y-.02),scale(y+.02))+.1
    points=[]
    lows=[]
    states=[]
    for j,d in enumerate(ds):
        t=d.transform
        i,k=d.index(x,y)
        if not(0<=i<d.height and 0<=k<d.width):
            states.append(-1)
        else:states.append(int(d.read(1,window=((i,i+1),(k,k+1)))[0,0]))
        a,b=max(0,i-160),min(d.height,i+161)
        l,r=max(0,k-160),min(d.width,k+161)
        if b<=a or r<=l:continue
        z=d.read(1,window=((a,b),(l,r)))
        v,u=np.nonzero((z!=256)&((z>0)|(alt and j==1)))
        if not len(v):continue
        px=t.c+(u+l+.5)*t.a;py=t.f+(v+a+.5)*t.e
        points.append(np.column_stack([px-x,py-y])*up)
        # Triangle inequality for any location in an active native cell.
        # Upper diagonal bound by independent WGS84 scales.
        sep=G.inv(np.full(len(px),x),np.full(len(px),y),px,py)[2]
        lows.append(sep.min()-.5*np.linalg.norm(up*np.array([t.a,t.e])))
    if not points:return 660.,np.inf,states
    tree=cKDTree(np.concatenate(points))
    span=np.array([dx,dy])*up
    n=32
    v,u=np.mgrid[0:n,0:n]
    sub=(np.column_stack([u.ravel(),v.ravel()])+.5)/n-.5
    upper=tree.query(sub*span)[0].max()+np.linalg.norm(span/n)/2
    return min(660.,float(min(lows))-.01),float(upper),states
with rio.Env(GDAL_CACHEMAX=64000000),ExitStack() as s:
    ds=[s.enter_context(rio.open(p)) for p in paths]
    for mode in ('base','alt'):
        seen=set()
        for r in csv.DictReader(open(mode+'_witness.csv')):
            if r['certified']!='1':continue
            origin=(float(r['lon']),float(r['lat']))
            center=(float(r['lon2']),float(r['lat2']))
            sep=G.inv(*origin,*center)[2]
            low,_,states=verify(ds,center,mode=='alt')
            print(mode,r['component'],'geodesic triangle lower',np.floor(low*100)/100,'m',states)
            assert low>=120.01 and sep+1<low+float(r['initial_m'])
            assert r['outer'] not in seen
            seen.add(r['outer'])
        print(mode,'distinct enclosed',len(seen))
    up=[]
    for r in csv.DictReader(open('base_extra.csv')):
        center=(float(r['lon']),float(r['lat']))
        _,upper,_=verify(ds,center,False)
        up.append(upper)
    print('upper m for extra full coarse cells',len(up),round(max(up),3),'unresolved',sum(a>=120 for a in up))
