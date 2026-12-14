from core import *
from scipy.ndimage import binary_closing
from rasterio.features import shapes,rasterize
from collections import Counter

def ag():
    # Recompute the archived corridor with independent EPSG:4978 conversion.
    xyz=Transformer.from_crs(4979,4978,always_xy=True)
    sat=np.array(xyz.transform(64.535,-1.646,35794000))
    r0=np.linalg.norm(sat-np.array(xyz.transform(93,-34.7,0)))
    result=[];details=[]
    agfiles=sorted((audit/'data/raw').glob('mosaic5m_z10_*.tif'))
    assert len(agfiles)==7
    for f in agfiles:
        key=f.stem.split('_',2)[-1]
        with rasterio.open(f)as m,rasterio.open(f.with_name('bathy_'+key+'.tif'))as b:
            assert m.shape==b.shape and m.transform==b.transform
            t=m.transform
            covered=m.read(1)>0
            z=b.read(1)
            valid_z=np.isfinite(z)&(z!=b.nodata)
        Y,X=np.indices(z.shape)
        x=t.c+(X+.5)*t.a;y=t.f+(Y+.5)*t.e
        q=sat[:,None,None]-np.array(xyz.transform(x,y,np.zeros_like(x)))
        d=np.linalg.norm(q,axis=0)
        a,b=np.deg2rad(x),np.deg2rad(y)
        dot=(q[0]*np.cos(a)+q[1]*np.sin(a))*np.cos(b)+q[2]*np.sin(b)
        keep=valid_z&(abs(d-r0)<=40000*np.sqrt(1-(dot/d)**2))
        def scales(y):
            z=np.deg2rad(y)
            return t.a*(111412.84*np.cos(z)-93.5*np.cos(3*z)), -t.e*(111132.92-559.82*np.cos(2*z)+1.175*np.cos(4*z))
        width,height=scales(y[:,0])
        radius=max(5,round(4000/max(scales(y[:,0].mean()))))
        g=np.arange(-radius,radius+1)**2
        closed=binary_closing(np.pad(covered,radius,mode='edge'),g[:,None]+g<=radius**2)
        blank=closed[radius:-radius,radius:-radius]&~covered&keep
        polys=[shape(p)for p,k in shapes(blank.astype('uint8'),mask=blank,transform=t,connectivity=4)]
        if polys:assert np.array_equal(blank,rasterize(polys,out_shape=z.shape,transform=t)>0)
        area=np.dot(blank.sum(1),width*height)*1e-6
        details.append([key,len(polys),radius,blank.sum(),area,width.mean(),height.mean()])
        for j,p in enumerate(polys,1):
            result.append(['AGY',key+'.'+str(j),p])
    report=json.load(open(audit/'results/arc7_unblinded_audit.json'))
    observed=sum(r[4]for r in details)
    expected=report['total_phase2_interior_holiday_km2']
    print('AGY raw area km2',round(observed,4),'target',expected,'components',len(result),flush=True)
    assert abs(observed-expected)<.051
    save('sectors','sector parts radius_pixels missing_cells area_km2 dx dy',details)
    return result

def rings(name,geom):
    return [[name,str(k)+'.'+str(j),Polygon(poly)] for k,p in enumerate(parts(geom),1) for j,poly in enumerate(p.interiors,1)]

def main():
    extended,gp=domain()
    out=ag()
    for q in geoms('simsmall/src/areas.geojson'):
        kind=q['properties']['group']
        if kind=='atsbgap':
            pp=parts(shape(q['geometry']))
            assert len(pp)==40
            out.extend(['ATSBmap',str(i),v]for i,v in enumerate(pp,1))
        elif kind=='atsb':
            out+=rings('ATSBoutline',shape(q['geometry']))
    for q in geoms('simsmall/src/atsb_coverage.geojson'):
        out+=rings('approx_'+q['properties']['layer'],shape(q['geometry']))
    for q in geoms('mh370/oi2018_gaps.geojson'):
        out.extend([q['properties']['layer'],str(i),v]for i,v in enumerate(parts(shape(q['geometry'])),1))
    for name in ('sss_deeptow','sas_dhj','sas_gophoenix'):
        file='phase2_'+name+'.geojson'
        official=shape(geoms('marknewcoverage/src/'+file)[0]['geometry'])
        other=shape(json.load(open(audit/'data/raw'/file))['features'][0]['geometry'])
        assert s.equals_exact(official,other,tolerance=1e-10)
        print('official',name,'valid',official.is_valid,'polygons',len(parts(official)))
        out+=rings(name,official)
    names=np.array([r[0]for r in out])
    idx=np.array([r[0]+'-'+str(r[1])for r in out])
    assert len(set(idx))==len(idx)
    geom=np.asarray([r[2]for r in out])
    broken=~s.is_valid(geom)
    for j in np.where(broken)[0]:geom[j]=valid(geom[j])
    whole=areas_xy(geom)
    clipped=s.intersection(geom,extended)
    a=areas_xy(clipped)
    good=a>0
    assert (~good).any() and not s.is_empty(clipped[good]).any()
    center=s.point_on_surface(clipped[good])
    xx=np.zeros(len(a));yy=xx.copy()
    xx[good]=s.get_x(center);yy[good]=s.get_y(center)
    fails=~s.covers(clipped[good],center)
    print('subpixel point exceptions',int(fails.sum()),'max m2',np.max(a[good][fails],initial=0))
    for j in np.where(good)[0][fails]:
        p=max(parts(clipped[j]),key=lambda u:u.area)
        xx[j],yy[j]=p.exterior.coords[0]
    assert s.covers(clipped[good],s.points(xx[good],yy[good])).all()
    seen={};aliases=[];canonical=[]
    with open('outer.geojsonl','w')as f:
        for j in np.where(good)[0]:
            key=(names[j],s.normalize(clipped[j]).wkb)
            if key in seen:aliases.append([idx[j],seen[key]]);continue
            canonical.append(j)
            seen[key]=idx[j]
            obj=dict(type='Feature',properties={'id':str(idx[j]),'source':str(names[j])},geometry=mapping(clipped[j]))
            f.write(json.dumps(obj,separators=(',',':'))+'\n')
    save('aliases','duplicate canonical',aliases)
    save('polygons','id source repaired full_m2 outer_m2 representative_lon representative_lat',(
        [idx[j],names[j],int(broken[j]),whole[j],a[j],xx[j]if good[j]else'',yy[j]if good[j]else''] for j in range(len(out))))
    totals=[]
    for k in sorted(set(names)):
        m=names==k
        p=m&good
        totals.append([k,m.sum(),broken[m].sum(),p.sum(),(names[canonical]==k).sum(),
                       whole[m].sum()/1e6,a[p].sum()/1e6,(a[p]>=np.pi*120**2).sum()])
        print(k,'total, invalid, extended, unique, full km2, outer km2, area eligible',*[round(float(x),3)for x in totals[-1][1:]])
    save('maps','source total repaired in_domain distinct full_km2 outer_km2 area_ge_disk',totals)
    # Links express overlaps; keep original record types separate.
    j=np.array(canonical)
    rows=[]
    for left in ('ATSBmap','AGY','sss_deeptow'):
        for right in ('ATSBmap','AGY','sss_deeptow','approx_deeptow','ATSBoutline'):
            if left==right or left=='AGY'and right=='ATSBmap' or left=='sss_deeptow'and right in ('ATSBmap','AGY'):continue
            u=j[names[j]==left];v=j[names[j]==right]
            for p,q in intersecting(clipped[u],clipped[v]):rows.append([idx[u[p]],idx[v[q]]])
    save('links','left right',rows)
    print('links',Counter((l.split('-')[0],r.split('-')[0])for l,r in rows))
if __name__=='__main__':main()
