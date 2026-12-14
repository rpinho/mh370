from plane import *
import shapely as shp
def integral(degrees):
    # Surface area element integrated along the meridian, per radian longitude.
    e2=1-(1-1/298.257223563)**2
    y=np.sin(np.radians(degrees))
    return .5*6378137**2*(1-e2)*(y/(1-e2*y**2)+np.arctanh(np.sqrt(e2)*y)/np.sqrt(e2))
def check(tiles):
    z,ex,ey=tiles[0]
    x,y=axes(tiles)
    cx=(x[:-1]+x[1:])*.5
    cy=(y[:-1]+y[1:])*.5
    gp=sample(*tiles[0],cx[None,:],cy[:,None])>0
    dx=np.radians(np.diff(x))
    dy=np.diff(integral(y))
    a=dy@gp@dx
    orig=np.diff(integral(ey))@z@np.radians(np.diff(ex))
    assert abs(a-orig)<.003
    print('WGS84 GP area m2',round(a,4),'D',round(2*np.sqrt(a/np.pi),4))
    empty=gp.copy()
    for tile in tiles[1:]:
        q=sample(*tile,cx[None,:],cy[:,None])
        active=(q>0)&(q!=256)
        print('individual WGS84 coverage percent',round(100*(dy@(gp&active)@dx)/a,9))
        empty&=~active
    residue=dy@empty@dx
    print('union WGS84 coverage percent',round(100*(1-residue/a),9),'missing m2',round(residue,6))
    i,j=np.nonzero(empty)
    if not len(i):return
    d=G.inv(np.full(len(i),lon),np.full(len(i),lat),cx[j],-cy[i])[2]
    print('missing rectangles',len(i),'distance of rectangle midpoints to query m',np.round([d.min(),d.max()],3))
    # Independently enumerate intersections. Tile grids extend at least one cell beyond GP.
    # Begin with the sparse uncovered native rectangles of DHJ, then clip with GP,
    # phase0 and phase1 cell rectangles using GEOS.
    m,u,v=tiles[1]
    r,c=np.where((m<=0)|(m==256))
    # Discard DHJ cells whose GP rectangle contains no candidate blank pixels.
    sat=np.pad(z.astype(np.int32).cumsum(0,dtype=np.int32).cumsum(1,dtype=np.int32),((1,0),(1,0)))
    i0=np.clip(np.searchsorted(ex,u[c])-1,0,len(ex)-1)
    i1=np.clip(np.searchsorted(ex,u[c+1]),0,len(ex)-1)
    j0=np.clip(np.searchsorted(ey,v[r])-1,0,len(ey)-1)
    j1=np.clip(np.searchsorted(ey,v[r+1]),0,len(ey)-1)
    use=(sat[j1,i1]-sat[j1,i0]-sat[j0,i1]+sat[j0,i0])>0
    c,r=c[use],r[use]
    parts=shp.box(u[c],v[r],u[c+1],v[r+1])
    for k in (0,2,3):
        m,u,v=tiles[k]
        pool=[]
        for rect in parts:
            x0,y0,x1,y1=rect.bounds
            ia,ib=np.searchsorted(u,[x0,x1])
            ja,jb=np.searchsorted(v,[y0,y1])
            for row in range(max(0,ja-1),min(m.shape[0],jb)):
                for col in range(max(0,ia-1),min(m.shape[1],ib)):
                    q=m[row,col]
                    if (q==1 if k==0 else q<=0 or q==256):
                        cut=rect.intersection(shp.box(u[col],v[row],u[col+1],v[row+1]))
                        if cut.area>0:pool.append(cut)
        parts=pool
    check=0
    for box in parts:
        x0,y0,x1,y1=box.bounds
        check+=np.radians(x1-x0)*(integral(y1)-integral(y0))
    assert abs(check-residue)<.001
    print('independent GEOS missing m2',round(check,6))
