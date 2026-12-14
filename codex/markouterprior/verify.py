from points import *
from scipy.ndimage import label
from shapely.ops import unary_union
from scipy.spatial import cKDTree
from pyproj import Geod
from collections import defaultdict
def topology(ds,p,pts,pad=900):
    base=ds[-1]
    j,i=base.index(*p)
    t=base.transform
    x=t.c+(i-pad+np.arange(2*pad+2))*t.a
    y=t.f+(j-pad+np.arange(2*pad+2))*t.e
    blank=base.read(1,window=((j-pad,j+pad+1),(i-pad,i+pad+1)))==0
    assert blank.shape==(len(y)-1,len(x)-1)
    for k,d in enumerate(ds[:-1]):
        t=d.transform
        def ranges(a,n):
            lo=np.clip(np.floor(a[:-1]-1e-6).astype('i'),0,n)
            hi=np.clip(np.ceil(a[1:]+1e-6).astype('i'),0,n)
            low=lo.min()
            return lo-low,hi-low,low,hi.max()
        il,ih,l,r=ranges((x-t.c)/t.a,d.width)
        jl,jh,a,b=ranges((y-t.f)/t.e,d.height)
        if r==l or b==a:continue
        z=d.read(1,window=((a,b),(l,r)))
        valid=(z!=256)&((z>0)|(k==1))
        count=np.pad(valid.cumsum(0).cumsum(1),((1,0),(1,0)))
        frac=count[np.ix_(jh,ih)]-count[np.ix_(jl,ih)]-count[np.ix_(jh,il)]+count[np.ix_(jl,il)]
        blank&=frac==0
    fill,edge=local_label(blank,pad,pad)
    assert fill is not None
    for pt in pts:
        r,c=base.index(*pt)
        assert fill[r-j+pad,c-i+pad]
    return int(fill.sum()),int(edge)
def probes(ds,xy):
    data=[]
    x,y=np.array(xy).T
    for d in ds:
        t=d.transform
        ix=np.floor((x-t.c)/t.a).astype('int64')
        iy=np.floor((y-t.f)/t.e).astype('int64')
        valid=(ix>=0)&(iy>=0)&(ix<d.width)&(iy<d.height)
        z=np.full(len(x),-1,'i')
        # Group requests by native block to avoid fixture movement.
        h,w=d.block_shapes[0]
        order=np.where(valid)[0]
        block=(iy//h)*100000+(ix//w)
        for k in np.unique(block[order]):
            kx=(k%100000)*w;ky=(k//100000)*h
            ids=order[block[order]==k]
            a=d.read(1,window=((ky,ky+h),(kx,kx+w)))
            z[ids]=a[iy[ids]-ky,ix[ids]-kx]
        data.append(z)
    return np.array(data).T

def main():
    domain_shape,gp=domain()
    keys,polys,tree=loadpolys()
    sources=np.array([k.split('-')[0]for k in keys])
    area=areas_xy(polys)
    kinds={'ATSBmap','AGY','sss_deeptow'}
    unique={k:s.union_all(polys[sources==k])for k in sorted(kinds)}
    for k,p in unique.items():print(k,'dissolved km2',round(areas_xy(p)/1e6,5))
    for k1,k2 in [('ATSBmap','AGY'),('sss_deeptow','ATSBmap'),('sss_deeptow','AGY')]:
        print(k1,k2,'overlap km2',round(areas_xy(unique[k1]&unique[k2])/1e6,5))
    # Control for the true scope of the registered map.
    review=next(shape(r['geometry'])for r in geoms('simsmall/src/areas.geojson')if r['properties']['group']=='review')
    assert gp.covers(review)
    print('derived review within GP',gp.covers(review))
    prior_image=list(csv.DictReader(open('image_refs.csv')))
    pts=[r for r in csv.DictReader(open('points.csv'))if r['region']=='outer']
    probes_p=[(r['source'],'pt'+r['key'],float(r['lon']),float(r['lat']))for r in pts]
    retained=[r for r in csv.DictReader(open('polygons.csv'))if float(r['outer_m2'])>0 and (r['source']!='sss_deeptow' or float(r['outer_m2'])>=np.pi*120**2)]
    probes_p.extend((r['source'],r['id'],float(r['representative_lon']),float(r['representative_lat']))for r in retained)
    with ExitStack() as stack:
        ds=[stack.enter_context(rasterio.open(W/p))for p in files]
        for k in ['outer1','outer2']:
            anchors=[(float(r['lon']),float(r['lat']))for r in prior_image if r['class']==k]
            print(k,'conservative common blank cells, clipped',topology(ds,anchors[0],anchors))
        data=probes(ds,[q[2:]for q in probes_p])
    rows=[];stats=defaultdict(Counter)
    for r,v in zip(probes_p,data):
        positive=any((v>=1)&(v<=255))
        rows.append([*r,*v,int(positive),int(positive or v[1]==0)])
        stats[r[0]].update(['positive'if positive else 'blank'])
    for k,v in sorted(stats.items()):print(k,v)
    save('probes','source id lon lat gp_code dhj_code auv_code dt_code positive dhj_zero_positive',rows)
    output=[]
    for cod,path in [('swath','mh370_sas_swath_pod_map/results/top15_pockets.csv'),('armada','mh370_armada_residual_map/results/residual_pockets.csv')]:
        for j,r in enumerate(csv.DictReader(open(A/path)),2):
            bbox=box(*[float(r[v])for v in ['lon_min','lat_min','lon_max','lat_max']])
            output.append([cod,j,r['rank'],r.get('model',''),r.get('cause',r.get('pocket_type')),r['centroid_lon'],r['centroid_lat'],*bbox.bounds,int(bbox.intersects(domain_shape))])
    save('context','source row rank model type lon lat xmin ymin xmax ymax outer_bbox_intersection',output)
    print('broad context boxes',len(output))
if __name__=='__main__': main()
