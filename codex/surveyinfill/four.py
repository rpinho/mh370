from report import *
from rawmap import image,geo,guess,np
from pyproj import Transformer
from scipy.ndimage import binary_closing,distance_transform_edt as edt
sites={'C5':(93.8291459,-34.168172),'C6':(93.8358171,-34.1730105),'C8':(94.0564109,-33.9884),'C7':(94.8547292,-33.4148418)}
def charts():
 utm=Transformer.from_crs(4326,32746,always_xy=True)
 def basis(q,kind):
    a,b=q[0]-94,q[1]+34
    if kind=='quadratic':return [a,b,1,a*b,a*a,b*b]
    if kind=='bilinear':return [a,b,1,a*b]
    if kind=='affine':return [a,b,1]
    u,v=utm.transform(*q)
    return [u/1e5,v/1e5,1]
 print('C5 to C6 km',round(dist(sites['C5'],sites['C6']),3))
 for k in ['u10','u18']:
    img=image(k);Y=np.array(guess(k))
    latlon=[q for q in geo if q!=(94,-34)]
    scale=np.mean([dist(latlon[0],latlon[i])/np.linalg.norm(Y[0]-Y[i]) for i in [2,5]])
    green=np.linalg.norm(img-[168,206,194],axis=2)
    def signed(mask):return (edt(mask)-edt(~mask))*scale
    sat=img[:,:,2]-img[:,:,0]
    maps=[signed(green<=tol) for tol in [20,45,75]]
    maps.append(signed(binary_closing(green<=45,iterations=2)))
    maps.append(signed(sat<=60))
    for kind in ['utm','quadratic','bilinear','affine']:
        X=np.array([basis(q,kind)for q in latlon])
        full=np.linalg.lstsq(X,Y,rcond=None)[0]
        rng=np.random.default_rng(230708)
        Ys=Y[None,:,:]+rng.uniform(-1,1,(4096,8,2))
        coef=np.linalg.pinv(X)@Ys
        for name,q in sites.items():
            px=basis(q,kind)@full
            x,y=np.rint(px).astype(int)
            vals=[round(float(m[y,x]),2) for m in maps]
            pxs=np.einsum('i,nij->nj',basis(q,kind),coef)
            xx,yy=np.rint(pxs).astype(int).T
            passes=int(np.sum(green[yy,xx]<=45))
            print(k,kind,name,np.round(px,2),img[y,x].astype(int),'RGB20,45,75; close2; nonblue km',vals,'erosion2',int(maps[1][y,x]>2*scale),'hits/4096',passes)
def polygons():
 for f in sorted(Path("data").glob("*.geojson")):
    d=json.load(f.open())['features']
    pts=[];polys=[]
    for a in d:
      p=a['properties'];g=a['geometry'];c=g['coordinates']
      if g['type']=='Point':pts.append((c,p['from_utc'],p['to_utc']))
      if g['type'] in ('MultiPolygon','Polygon'):
        if 'site' in p and p['site']!='site-1':continue
        polys.extend(c if g['type']=='MultiPolygon' else [c])
    for name,q in sites.items():
        def check(fn):
            return any(fn(q,poly[0]) and not any(fn(q,h) for h in poly[1:]) for poly in polys)
        if polys:
            assert check(wind)==check(ray)
            edges=[(between(q,x,y),x,y)for poly in polys for ring in poly for x,y in zip(ring,ring[1:])]
            best=min(edges)
            ds=min(minseg(q,x,y)[0]for (d,_),x,y in edges if d<best[0][0]+.5)
            print(f.name,name,'km inside',round(ds*(1 if check(ray) else -1),3))
        if pts:print(f.name,name,'nearest GFW',min((round(dist(q,x),3),u,v,x) for x,u,v in pts))
def tracks():
 for f in 'sc1','sc2','sc3','sc4','phase1','phase2','phase3','tracking':
    rows=js(f)
    nominal=.5 if f=='tracking' else 1.
    for name,q in sites.items():
        seg=[]
        for (t,a,_),(u,b,_) in zip(rows,rows[1:]):
            h=(u-t).total_seconds()/3600
            if h!=nominal:continue
            sp=dist(a,b)/h/1.852
            if sp>20:continue
            D=dist(q,a)+dist(q,b)
            seg.append((between(q,a,b)[0],t,a,b,h,sp,D))
        d,t,s=min((dist(q,a),t,s)for t,a,s in rows)
        dt=min((max(0,(D-20*1.852*h)/2),t)for _,t,a,b,h,sp,D in seg)
        def best(v):
            ds=min(r[0] for r in seg if r[5]<=v)
            km,T,S=min((minseg(q,a,b)[0],t,sp)for r,t,a,b,h,sp,D in seg if sp<=v and r<=ds+1)
            assert abs(km-ds)<.05
            return round(km,3),T.strftime('%Y-%m-%d %H:%M'),round(S,2)
        print(f,name,'fix',round(d,3),t,s,'segments all/2/3/5 kt',[best(v)for v in (20,2,3,5)],'floor',round(dt[0],2))
if __name__=='__main__':
 charts();polygons();tracks()
