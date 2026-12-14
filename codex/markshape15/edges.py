from analysis import *
def edgeAxis(a):
    # Length-weighted 4th moment of contour edges. Both directions of a right angle count alike.
    boundary=max(cv.findContours(a.mask,cv.RETR_EXTERNAL,cv.CHAIN_APPROX_SIMPLE)[0],key=cv.contourArea)
    poly=cv.approxPolyDP(boundary,2,True).reshape(-1,2)
    e=np.roll(poly,-1,axis=0)-poly
    theta=np.arctan2(e[:,0],e[:,1])
    w=np.linalg.norm(e,axis=1)
    m=np.average(np.exp(4j*theta),weights=w)
    return np.rad2deg(np.angle(m)/4)%90,abs(m)
def overlap(a,b,v,heading):
    u=unit(heading)
    def interval(h,off):
        p=h.p@u+off
        return np.min(p)-2.5,np.max(p)+2.5
    l,r=interval(a,0)
    m,n=interval(b,v@u)
    return v@u, min(r,n)-max(l,m),(min(r,n)-max(l,m))/(max(r,n)-min(l,m))
if __name__=='__main__':
    pts=centers()
    rows=[]
    with rasterio.open(files[0]) as d:
        for i,j,sd in paired(pts):
            if sd>=1500:continue
            def one(n):
                z=patch(d,pts[n],np.arange(-1200,1201,5),0)
                return Hole((z==0)|(z==256))
            a,b=one(i),one(j)
            assert not(a.clipped or b.clipped)
            x,xx=edgeAxis(a)
            y,yy=edgeAxis(b)
            h=(x+y)/2
            v=vector(i,j,'gp',pts,{(i,'gp'):a,(j,'gp'):b})
            rows.append([i,j,x,xx,y,yy,h,*overlap(a,b,v,h)])
    csvout('edges','a b axis_a concentration_a axis_b concentration_b avg_axis along_offset_m span_overlap_m overlap_ratio',rows)
