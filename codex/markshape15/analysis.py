from geometry import *
import rasterio
from rasterio.windows import Window
import itertools
from contextlib import ExitStack
files=['../../surveygap/raw/gp.tif','../../turncomplete/raw/dhj_full.tif','../../markrepeat/raw/phase0.tif','../../markrepeat/raw/phase1.tif']
def centers():
    return {int(row['component']): np.array([float(row['test_lon']),float(row['test_lat'])]) for row in csv.DictReader(open('../../markfullscan/src/primary_refined.csv')) if row['has_disk']=='yes'}
def step(c):
    lon,lat=c
    return np.array([geo.inv(lon-.005,lat,lon+.005,lat)[2],geo.inv(lon,lat-.005,lon,lat+.005)[2]])*100
def patch(d,c,axis,k):
    t=d.transform
    lon=c[0]+axis/step(c)[0]
    lat=c[1]+axis/step(c)[1]
    x=np.floor((lon-t.c)/t.a).astype(int)
    y=np.floor((lat-t.f)/t.e).astype(int)
    box=Window(x.min(),y.min(),x.max()-x.min()+1,y.max()-y.min()+1)
    out=d.read(1,window=box,boundless=True,fill_value=(256 if k==1 else 0))
    return out[(y-y.min())[:,None],(x-x.min())[None,:]]
def process(dataset,pts):
    holes={}
    rows=[];texture_rows=[]
    for n,c in pts.items():
        for res in [5,2.5]:
            r=2000
            axis=np.arange(-r,r+res,res)
            layers=[patch(d,c,axis,k) for k,d in enumerate(dataset)]
            present=[(im>0)&(im!=256)for im in layers]
            miss=~np.logical_or.reduce(present)
            if res==5:
                for k,(im,m) in enumerate(zip(layers,present)):
                    outside=(axis[None,:]**2+axis[:,None]**2>500**2)
                    az,coh=texture(im,m&outside,res)
                    texture_rows.append([n,k,int(im[len(axis)//2,len(axis)//2]),100*m.mean(),az,coh])
            cases=[('fine' if res<5 else 'base',miss,4)]
            if res==5:cases.extend([('eight',miss,8),('dhjzero',miss&(layers[1]!=0),4)])
            for case,mask,conn in cases:
                obj=Hole(mask,res,conn)
                if not obj.masked:
                    rows.append([n,case,0,'']+['']*8)
                    continue
                holes[n,case]=obj
                rows.append([n,case,1,int(obj.clipped),obj.area/1e6,*obj.c,*obj.spans,obj.aspect,obj.az,np.linalg.norm(obj.c)])
    csvout('shape','id case absent clipped area_km2 east_m north_m major_m minor_m aspect bearing centroid_offset_m',rows)
    csvout('texture','id layer center_value present_pct stripe_bearing coherence',texture_rows)
    return holes
def paired(pts):
    nn={i:min((geo.inv(*pts[i],*pts[j])[2],j)for j in pts if i!=j)for i in pts}
    return [(i,j,d)for i,(d,j) in nn.items() if i<j and nn[j][1]==i and d<4000]
def vector(i,j,case,pts,holes):
    aa=pts[i]+holes[i,case].c/step(pts[i])
    bb=pts[j]+holes[j,case].c/step(pts[j])
    az,_,length=geo.inv(*aa,*bb)
    return unit(az)*length
def measure(pts,holes):
    rows=[];active=[]
    for i,j,sd in paired(pts):
        for case in ['base','fine','eight','dhjzero']:
            if (i,case) not in holes or (j,case) not in holes:continue
            a,b=holes[i,case],holes[j,case]
            if a.clipped or b.clipped:continue
            v=vector(i,j,case,pts,holes)
            d=np.linalg.norm(v)
            u=v/d
            M=mirror(u)
            az=bearing(v)
            gap,along,sep=sections(a,b,v)
            rows.append([i,j,int(sd<1500),case,sd,d,az,(az+90)%180,min(a.area,b.area)/max(a.area,b.area),
                delta(a.az,b.az),delta(bearing(M@unit(a.az)),b.az),dice(a,b,M),dice(a,b,np.eye(2)),gap,len(sep)*a.step,*np.percentile(sep,[5,50,95])])
            if case=='base' and sd<1500:active.append((a,b,M,az))
    csvout('pairs','a b primary case site_m centroid_m cross_az track_az area_ratio parallel_diff_deg reflected_diff_deg mirror_Dice translated_Dice projected_gap_m section_length_m gap_p05_m gap_median_m gap_p95_m',rows)
    return active
def null(active):
    if not active:return
    rng=np.random.default_rng(415)
    angles=[e[-1]for e in active]
    act=resultant(angles)
    ns=8192
    iso=abs(np.mean(np.exp(2j*rng.uniform(0,np.pi,(ns,len(angles)))),axis=1))
    print('pairs',len(active),'axis R',round(act,6),'isotropic >=',int((iso>=act).sum()),'of',ns)
    rotcurve=np.array([[dice(a,b,rot(theta)@M)for theta in range(360)]for a,b,M,az in active])
    obs=rotcurve[:,0].mean()
    rotation=np.mean([rng.choice(curve,ns) for curve in rotcurve],axis=0)
    perm=[]
    for p in itertools.permutations(range(len(active))):
        perm.append(np.mean([dice(a,active[p[i]][1],M)for i,(a,b,M,az)in enumerate(active)]))
    for name,dist in [('rotation',rotation),('permutation',np.array(perm))]:
        print(name,'mean mirror Dice',round(obs,5),'null >=',int((dist>=obs).sum()),'of',len(dist),'p05 p50 p95',np.percentile(dist,[5,50,95]).round(4))
if __name__=='__main__':
    pts=centers()
    assert len(pts)==15
    with ExitStack() as s:
        ds=[s.enter_context(rasterio.open(p)) for p in files]
        holes=process(ds,pts)
    active=measure(pts,holes)
    null(active)
