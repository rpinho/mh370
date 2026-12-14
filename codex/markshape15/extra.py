from analysis import *

def wide(data,pts):
    rows=[]
    for i in [431,1606]:
        c=pts[i]
        for radius in (4000,6000):
            axis=np.arange(-radius,radius+5,5.)
            absent=np.ones((len(axis),len(axis)),bool)
            for k,d in enumerate(data):
                im=patch(d,c,axis,k)
                absent &= (im==0)|(im==256)
            h=Hole(absent)
            rows.append([i,radius,int(h.clipped),h.area/1e6,*h.spans,h.az,h.aspect])
            if not h.clipped:break
    csvout('expanded','id halfwidth_m clipped area_km2 long_m short_m bearing aspect',rows)
def bridge(data,pts):
    data_rows=[]
    profiles=[]
    cases={(int(row['id']),row['case']):row for row in csv.DictReader(open('shape.csv'))}
    for i,j,sd in paired(pts):
        if sd>1500:continue
        def cen(i):
            row=cases[i,'base']
            return pts[i]+np.array([float(row['east_m']),float(row['north_m'])])/step(pts[i])
        a,b=cen(i),cen(j)
        az,_,length=geo.inv(*a,*b)
        c=geo.fwd(*a,az,length/2)[:2]
        across=np.arange(-1000,1001,5.)
        along=np.arange(-1500,1501,5.)
        X,Y=np.meshgrid(across,along)
        xx=X*unit(az)[0]+Y*unit(az-90)[0]
        yy=X*unit(az)[1]+Y*unit(az-90)[1]
        Z=geo.fwd(np.full(X.size,c[0]),np.full(X.size,c[1]),np.rad2deg(np.arctan2(xx,yy)).ravel(),np.hypot(xx,yy).ravel())
        def native(d,k):
            x=np.floor((Z[0]-d.transform.c)/d.transform.a).astype(int)
            y=np.floor((Z[1]-d.transform.f)/d.transform.e).astype(int)
            box=Window(x.min(),y.min(),x.max()-x.min()+1,y.max()-y.min()+1)
            im=d.read(1,window=box,boundless=True,fill_value=256 if k==1 else 0)
            return im[y-y.min(),x-x.min()].reshape(X.shape)
        layers=[native(d,k)for k,d in enumerate(data)]
        gp=layers[0]
        valid=[(im>0)&(im!=256)for im in layers]
        other=np.logical_or.reduce(valid[1:])
        complete=other|valid[0]
        for region,z in [('mid',abs(X)<=100),('minus',abs(X+length/2)<=100),('plus',abs(X-length/2)<=100),('outer',(abs(X)>=750)&(abs(X)<=950))]:
            for domain,l in [('core',abs(Y)<=100),('flanks',(abs(Y)>=600)&(abs(Y)<=1300))]:
                ok=z&l
                score=[np.mean(p[ok])*100 for p in [valid[0],other,complete]]
                vals=gp[ok&valid[0]]
                data_rows.append([i,j,region,domain,*score,float(np.median(vals)) if len(vals) else ''])
        # Common support and intervening material at actual profile rows.
        missing=~complete
        u=missing[:,np.argmin(abs(across+length/2))]
        v=missing[:,np.argmin(abs(across-length/2))]
        for y0 in np.flatnonzero(u&v):
            traversed=complete[y0]
            mid=len(across)//2
            empty=np.flatnonzero(~traversed)
            near_left=empty[empty<=mid].max()
            near_right=empty[empty>=mid].min()
            profiles.append([i,j,along[y0],max(0,near_right-near_left-1)*5,int(traversed[mid])])
        for raw,name in [(valid[0],'gp'),(complete,'all')]:
            z=~raw
            L=z[:,np.argmin(abs(across+length/2))]
            R=z[:,np.argmin(abs(across-length/2))]
            union=(L|R)&(abs(along)<=600)
            shared=(L&R)&union
            print(i,j,name,'intercept union/shared m',union.sum()*5,shared.sum()*5,'midline valid',int(raw[shared,len(across)//2].sum()),'of',int(shared.sum()))
    csvout('material','a b region slice gp_pct other_pct any_pct gp_median',data_rows)
    csvout('bridge','a b along_m continuous_mid_m center_present',profiles)
    for i,j,sd in paired(pts):
        widths=[r[3]for r in profiles if r[0]==i and abs(r[2])<=600]
        if widths:print(i,j,'bridge width p05 p50 p95',np.percentile(widths,[5,50,95]).round(1))
if __name__=='__main__':
    pts=centers()
    with ExitStack() as s:
        ds=[s.enter_context(rasterio.open(p)) for p in files]
        wide(ds,pts)
        bridge(ds,pts)
