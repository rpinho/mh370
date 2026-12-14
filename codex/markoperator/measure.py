from reg import *
import csv
from xml.etree import ElementTree as ET
from shapely.geometry import shape,Polygon
lon0,lat0=93.982109273,-34.2625664219
prj=pyproj.Transformer.from_crs(4326,f'+proj=aeqd +lat_0={lat0} +lon_0={lon0} +ellps=WGS84 +units=km',always_xy=True)
def geo(x):return np.column_stack(prj.transform(*x.T,direction='INVERSE'))
def coords(x):return (x-[78,-20])*[60,-60]
def kms(x):return np.column_stack(prj.transform(*(x/[60,-60]+[78,-20]).T))
def csvout(path,labels,rows):
    with open(path,'w') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(labels.split())
        for r in rows:writer.writerow([round(float(e),5) if isinstance(e,(np.floating,float)) else e for e in r])
def areas():
    def features(path):return json.load(open('../../'+path))['features']
    target=next(shape(f['geometry']) for f in features('markleverage/src/queries.geojson') if f['properties']['name']=='full_common')
    traced=sh.union_all([shape(f['geometry']) for f in features('marknewcoverage/src/oi-2018-coverage-traced.geojson') if f['properties']['kind']=='covered'])
    s=next(p.findtext('.//{*}coordinates') for p in ET.parse('../../markgrid/src/raw/doc.kml').iterfind('.//{*}Placemark') if (p.findtext('{*}name') or '').startswith('Ocean Infinity 2018'))
    outline=sh.make_valid(Polygon([[float(t) for t in p.split(',')[:2]] for p in s.split()]))
    def select(pt,poly):return sh.contains_xy(poly,*geo(pt).T)
    def sample(n,d):
        x=np.arange(-n,n+1)*d
        return np.array(np.meshgrid(x,x)).reshape(2,-1).T
    a=sample(150,.2)
    w=a[select(a,target)]
    assert select(w,outline).mean()>.99 and select(w,traced).mean()<.01
    b=sample(180,.5)
    b=b[(np.linalg.norm(b,axis=1)>35)&(np.linalg.norm(b,axis=1)<=90)&select(b,outline)]
    pos=select(b,traced)
    return w,b[pos],b[~pos]
def sample(L,j,z,tol=0):
    # +1 operator, -1 older, 0 obscured or indeterminate
    pix=np.rint(inv(L,coords(geo(z)))).astype(int)
    x,y=pix.T
    assert (x>=0).all() and (y>=0).all() and x.max()<images[j].shape[1] and y.max()<images[j].shape[0]
    rgb=images[j][y,x,::-1].astype(float)
    r,g,b=rgb.T
    if j==0:
        older=(rgb.mean(1)>70-tol)&(rgb.mean(1)<150+tol)&(np.ptp(rgb,axis=1)<35+tol)
        operator=(g-r>55-tol)&(g-b>15-tol)&(g>90-tol)&(g<180+tol)
    else:
        def legend(y):
            mid=np.median(images[1][y-5:y+6,182:194,::-1],axis=(0,1))
            return np.linalg.norm(rgb-mid,axis=1)<25+tol
        operator,older=legend(636),legend(655)
    # If relaxed thresholds overlap the result defaults to indeterminate.
    return operator.astype(int)-older.astype(int),pix
def fr(y):return [(y==k).mean()*100 for k in [-1,1,0]]
def assess(j,src):
    center=coords(np.array([[lon0,lat0]]))
    fits=[];held=[];tests=[]
    for phase in range(5):
        L,r=run(j,src,phase)
        fits.append(L)
        xy=inv(L,center)
        assert np.linalg.norm(position(L,xy)-center)<.001
        sub=r[np.arange(len(r))%5==phase]
        predicted=kms(position(L,sub[:,:2]))
        error=np.linalg.norm(predicted-kms(sub[:,2:4]),axis=1)
        d=np.linalg.norm(predicted,axis=1)
        held.extend([[2019+j*5,src,phase,*u[:2],u[4],dist,e]for u,e,dist in zip(sub,error,d)])
        tests.append(xy[0])
    near=np.array(sorted([r[-3:]for r in held],key=lambda t:t[1]))
    L=fits[0]
    xy=tests[0]
    res=np.linalg.norm(kms(position(L,xy+np.eye(2))),axis=1)
    print(2019+j*5,src,'px',xy.round(2),'km_per_px',res.round(2),'fold max km',round(np.linalg.norm(kms(position(L,np.array(tests))),axis=1).max(),2))
    for label,points in [('all',near),('nearest5',near[:5]),('score>.30',near[near[:,0]>.30])]:
        print(label,len(points),'NCC',round(np.median(points[:,0]),3),'km to tiles',np.percentile(points[:,1],[0,100]).round(1),'error km median p95 max',np.percentile(points[:,2],[50,95,100]).round(2))
    return fits,held
if __name__=='__main__':
    w,yes,no=areas()
    print('samples',len(w),len(yes),len(no),'window km2',len(w)*.04)
    rows=[];held=[];shifts=[];refcols=[];coeffs={}
    for j in [0,1]:
        for src in ['ETO','GMT']:
            fits,h=assess(j,src)
            L=fits[0];held.extend(h)
            k=[2019+j*5,src]
            coeffs[str(k)]=L.round(7).tolist()
            for area,z in zip(['target','trace_and_outline','outline_only'],[w,yes,no]):
                for tol in [-10,0,10]:
                    y,pix=sample(L,j,z,tol)
                    rows.append([*k,area,tol,len(y),len(np.unique(pix[:,0]*10000+pix[:,1])),*fr(y)])
                    if tol==0:print(area,'older, OI, unknown',np.round(fr(y),2))
            if src=='ETO':refcols.append(sample(L,j,np.vstack([yes,no]))[0])
            for phase,model in enumerate(fits):
                shifts.append([*k,phase,0,0,*fr(sample(model,j,w)[0])])
            for dist in [2,5,10,20]:
                for deg in np.arange(0,360,22.5):
                    off=dist*np.array([np.cos(np.deg2rad(deg)),np.sin(np.deg2rad(deg))])
                    shifts.append([*k,0,dist,deg,*fr(sample(L,j,w+off)[0])])
                print(dist,'km grey min OI max unknown max', np.round([min(q[-3] for q in shifts[-16:]),max(q[-2] for q in shifts[-16:]),max(q[-1] for q in shifts[-16:])],2))
    a,b=refcols
    known=(a*b!=0)
    print('two map comparison off target: jointly readable, agreement there (%)',round(100*known.mean(),2),round(100*(a[known]==b[known]).mean(),2))
    csvout('scores.csv','year grid where tolerance samples unique_pixels older_pct OI_pct unknown_pct',rows)
    csvout('shift.csv','year grid fold shift_km angle_east_ccw_deg older_pct OI_pct unknown_pct',shifts)
    csvout('held.csv','year grid fold col row peak_ncc distance_to_target_km residual_km',held)
    Path('fit.json').write_text(json.dumps(coeffs,indent=1)+'\n')
