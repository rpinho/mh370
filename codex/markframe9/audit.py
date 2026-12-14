from plane import *
from contextlib import ExitStack
import rasterio as rio
paths=[l.strip().split()[1] for l in open('SHA256SUMS') if l.strip().endswith('.tif')]
def rows(f):
    with open(f) as q:return list(csv.DictReader(q))
def tile(ds,box):
    t=ds.transform
    assert t.b==t.d==0 and t.a>0 and t.e<0 and ds.crs.to_epsg()==4326
    a,b,c,d=box
    # Use east and south coordinates in degrees for monotonically increasing arrays.
    left=int(np.floor((a-t.c)/t.a))-1
    top=int(np.floor((-b-t.f)/t.e))-1
    right=int(np.ceil((c-t.c)/t.a))+1
    bottom=int(np.ceil((-d-t.f)/t.e))+1
    img=np.full((bottom-top,right-left),-1,dtype=int)
    l,r=max(0,left),min(ds.width,right)
    u,v=max(0,top),min(ds.height,bottom)
    if r>l and v>u:img[u-top:v-top,l-left:r-left]=ds.read(1,window=((u,v),(l,r)))
    return img,t.c+t.a*np.arange(left,right+1),-t.f-t.e*np.arange(top,bottom+1)
def component(ds,connect):
    i,j=ds.index(lon,lat)
    t=ds.transform
    sx=G.inv(lon,lat,lon+t.a,lat)[2]
    sy=G.inv(lon,lat,lon,lat+t.e)[2]
    for h in (300,600,1200,2400):
        v=ds.read(1,window=((i-h,i+h),(j-h,j+h)))
        assert v.shape==(2*h,2*h)
        lab,n=ndi.label(v==0,structure=ndi.generate_binary_structure(2,connect))
        k=lab[h,h]
        if not k:
            ids=np.flatnonzero(np.bincount(lab.ravel())*sx*sy>=np.pi*120**2)
            ids=ids[ids!=0]
            if not len(ids):continue
            cent=np.array(ndi.center_of_mass(v==0,lab,ids))
            d=np.linalg.norm((cent-h)*[sy,sx],axis=1)
            if d.min()>100:continue
            k=ids[d.argmin()]
        a,b=np.where(lab==k)
        if min(a.min(),b.min())==0 or max(a.max(),b.max())>=2*h-1:continue
        x,y=t*(b+j-h+.5,a+i-h+.5)
        cx,cy=x.mean(),y.mean()
        center_dist=G.inv(lon,lat,cx,cy)[2]
        z=(lab[a.min():a.max()+1,b.min():b.max()+1]==k).astype(int)
        xx=t.c+t.a*(np.arange(b.min(),b.max()+2)+j-h)
        yy=-t.f-t.e*(np.arange(a.min(),a.max()+2)+i-h)
        factor=sx/abs(t.a)*sy/abs(t.e)
        cov=np.cov(np.stack((b*sx,-a*sy)),bias=True)+np.diag([sx**2,sy**2])/12
        e,u=np.linalg.eigh(cov)
        angle=np.degrees(np.arctan2(*u[:,-1]))%180
        edt=ndi.distance_transform_edt(np.pad(z,1),sampling=(sy,sx))
        row,col=np.unravel_index(edt.argmax(),edt.shape)
        margin=.5*np.hypot(sx,sy)+.002*edt.max()+.01
        print(connect*4,'connectivity',len(a),'center',np.round([cx,cy],9),'offset m',round(center_dist,4))
        print('bbox W S E N',np.round([xx[0],-yy[-1],xx[-1],-yy[0]],9),'local-plane area m2',round(len(a)*sx*sy,3))
        print('equivalent D major minor az',np.round([2*np.sqrt(len(a)*sx*sy/np.pi),*4*np.sqrt(e[::-1]),angle],4))
        print('edt m and bracket',np.round([edt.max(),edt.max()-margin,edt.max()+margin],4),
              'best grid center',np.round([(xx[col]+xx[col-1])/2,-(yy[row]+yy[row-1])/2],9))
        return (z,xx,yy),x,y,factor
    raise ValueError('no enclosed match')
def audit():
    with ExitStack() as stack:
        ds=[stack.enter_context(rio.open(p)) for p in paths]
        for d in ds:
            print(d.name.split('/')[-1],d.nodata,d.shape,'at query',next(d.sample([(lon,lat)]))[0],
                  'inside',d.bounds.left<=lon<d.bounds.right and d.bounds.bottom<lat<=d.bounds.top)
        shape,x,y,factor=component(ds[0],1)
        sensitivity=component(ds[0],2)
        z,xx,yy=shape
        layers=[tile(d,(xx[0],yy[0],xx[-1],yy[-1])) for d in ds[1:]]
        from residual import check
        check([shape]+layers)
        vals=np.array([sample(*t,x,-y) for t in layers])
        areas,v=partition([shape]+layers)
        assert abs(areas.sum()*factor-abs(ds[0].transform.a*ds[0].transform.e)*len(x)*factor)<.001
        for idx,t in enumerate(layers):
            good=(v[idx]>0)&(v[idx]!=256)
            assert abs(literal(shape,t)-areas[good].sum())*factor<.0001
        for label,a,w in [('GPcenters',vals,np.ones(len(x))),('nativearea',v,areas)]:
            active=(a>0)&(a!=256)
            print(label,'atoms',len(w))
            for tag,q in zip(('dhj','phase0','phase1'),a):
                masks=[q<0,q==256,q==0,(q>0)&(q!=256)]
                print(tag,'outside 256 zero active',np.round([100*w[m].sum()/w.sum() for m in masks],8),
                      'active min max unique',([q[masks[-1]].min().item(),q[masks[-1]].max().item(),len(np.unique(q[masks[-1]]))] if masks[-1].any() else []))
            missing=~active.any(0)
            alt=missing&(a[0]!=0)
            print('primary / DHJ zero present missing fraction',np.round([w[missing].sum()/w.sum(),w[alt].sum()/w.sum()],12))
            if label=='nativearea':
                m2=w[missing].sum()*factor
                print('local-plane primary missing m2, area-equivalent radius upper',round(m2,5),round(np.sqrt(m2/np.pi),5))
        catalog=rows('../../markgeo15/src/components.csv')
        matches=[r for r in catalog if r['source']=='gp4' and abs(float(r['lon'])-x.mean())<1e-8 and abs(float(r['lat'])-y.mean())<1e-8]
        assert len(matches)==1 and int(matches[0]['pixels'])==len(x)
        key=matches[0]['id']
        print('GP prior',matches[0])
        for name in ('details','overlay'):
            print(name,[r for r in rows('../../markphase15/src/'+name+'.csv') if r['id']==key])
        for name in ('primary','dhj0valid'):
            other=rows('../../markfullscan/src/'+name+'_refined.csv')
            sep=lambda q:G.inv(x.mean(),y.mean(),float(q['test_lon']),float(q['test_lat']))[2]
            for data in (other,[r for r in other if r['has_disk']=='yes']):
                near=min(data,key=sep)
                print(name,len(data),'nearest',near['component'],round(sep(near),2),'m')
                query=lambda q:G.inv(lon,lat,float(q["test_lon"]),float(q["test_lat"]))[2]
                nearest=min(data,key=query)
                print("from query",nearest["component"],round(query(nearest),2),"m")
if __name__=='__main__':audit()
