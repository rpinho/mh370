"""Read the native Diagram 2 Site 1 JPEG and georeference eight graticule intersections."""
import pymupdf,pyproj,io,csv,hashlib,json
import numpy as np
from PIL import Image
pdf=pymupdf.open('../../marknewcoverage/src/u18.pdf')
assert 30 in {i[0]for i in pdf[1].get_images()}
data=pdf.extract_image(30)['image']
print('Diagram 2 Site 1 original JPEG sha256',hashlib.sha256(data).hexdigest())
rgb=np.asarray(Image.open(io.BytesIO(data)),float)
assert rgb.shape==(447,445,3)
xy=np.array([[101,18],[253,17.5],[404,20.5],[103,191],[399,194],[105,364],[249.5,364],[394,367]])
ll=np.array([[92,-32],[94,-32],[96,-32],[92,-34],[96,-34],[92,-36],[94,-36],[96,-36]])
tr=pyproj.Transformer.from_crs(4326,'+proj=aeqd +lon_0=94 +lat_0=-34 +ellps=WGS84 +units=m',always_xy=True)
A=np.c_[xy,np.ones(len(xy))]
B=np.array(tr.transform(*ll.T)).T
def fit(A,B):return np.linalg.lstsq(A,B,rcond=None)[0]
coef=fit(A,B)
def rms(y):return np.sqrt(np.mean((y*y).sum(1)))
e=rms(A@coef-B)
loo=rms(np.array([A[i]@fit(np.delete(A,i,0),np.delete(B,i,0))-B[i]for i in range(len(A))]))
print('Fit RMS / leave-one-out RMS meters',round(e,2),round(loo,2))
assert e<900 and loo<1400
def pixel(lon,lat):
    return (np.array(tr.transform(lon,lat)).T-coef[2])@np.linalg.inv(coef[:2])
# Independent check against a central patch of the wide mapped green strip.
color=np.median(rgb[68:83,344:356].reshape(-1,3),axis=0)
distance=np.linalg.norm(rgb-color,axis=2)
print('Shaded reference median',color)
def contains(vertices):
    y,x=np.indices(distance.shape)
    mask=np.zeros_like(distance,dtype=bool)
    for (u,v),(a,b) in zip(vertices[:-1],vertices[1:]):
        if b!=v:mask^=((v>y)!=(b>y))&(x<(a-u)*(y-v)/(b-v)+u)
    return mask
polys=json.load(open('witnesses.geojson'))['features']
with open('pixels.csv','w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('name x_center y_center xmin xmax ymin ymax native_centers below10 below20 below40 median_distance'.split())
    for p in polys:
        name=p['properties']['name']
        verts=np.array(p['geometry']['coordinates'][0])
        vertices=pixel(*verts.T)
        mask=contains(vertices)
        rgbdist=distance[mask]
        row=[name,*np.round(vertices[:-1].mean(0),2),*np.floor(vertices.min(0))[[0]].astype(int),int(np.ceil(vertices[:,0].max())),int(np.floor(vertices[:,1].min())),int(np.ceil(vertices[:,1].max())),int(mask.sum()),*(int((rgbdist<k).sum()) for k in [10,20,40]),round(np.median(rgbdist),2)]
        w.writerow(row)
        if name in ['strip_flip','strip_block_1','strip_block_2','strip_block_3']:
            print(*row,'median RGB',np.median(rgb[mask],axis=0))
    # Projection displacement for wrong sign and one 30-pixel displacement.
    vertices=pixel(*np.array(next(p for p in polys if p['properties']['name']=='strip_flip')['geometry']['coordinates'][0]).T)
    for dx,dy in [(0,0),(3,0),(-3,0),(0,3),(0,-3),(-30,-30),(30,30)]:
        mask=contains(vertices+[dx,dy])
        if max(abs(dx),abs(dy))<=3: assert sum(distance[mask]<40)==0
        print('offset',dx,dy,'within 40',sum(distance[mask]<40),'of',mask.sum())
import shapely as sh
yy,xx=np.indices(distance.shape)
enu=np.stack([xx,yy,np.ones_like(xx)],axis=-1)@coef
queries=json.load(open('queries.geojson'))['features']
with open('query_pixels.csv','w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('name coverage buffer_km native_count shaded10 shaded20 shaded40'.split())
    for q in queries:
        geom=sh.transform(sh.geometry.shape(q['geometry']),tr.transform,interleaved=False)
        for pad in [0,3750]:
            inner=geom.buffer(-pad)
            sh.prepare(inner)
            pick=sh.contains_xy(inner,enu[:,:,0],enu[:,:,1])
            zs=distance[pick]
            w.writerow([*q['properties'].values(),pad/1e3,len(zs),*(int(sum(zs<k)) for k in (10,20,40))])

# Exploratory, conservative chart-screen calculation. From the outline,
# make every disagreement unrelated to the southern disk adverse to South.
# Inside South allow unshaded, outline-only samples far from any colored
# pixel to have no 2018 detection. Every other southern dispute stays covered.
from scipy.ndimage import maximum_filter
values=np.load('tmp_targets.npy')
xi,yi=pixel(*values[:,:2].T).round().astype(int).T
assert xi.min()>8 and yi.min()>8 and xi.max()<435 and yi.max()<437
isoutline=values[:,2].astype(bool)
ds=values[:,3]
Z,H,zbad,hbad=np.load('tmp_norm.npy')
# For South, the outline is already adverse except for trace-only locations.
Z=Z-zbad-ds[~isoutline].sum()
H=H-hbad+ds[~isoutline].sum()
with open('chart_bounds.csv','w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('rgb_tolerance buffer_px samples_fixed_unshaded worst_numerator gap_pp'.split())
    for tol in [20,40,60]:
        for k in [0,1,2,3,4,5]:
            possible=maximum_filter(distance<tol,size=2*k+1)
            confirmed=isoutline & ~possible[yi,xi]
            q=ds[confirmed].sum()
            w.writerow([tol,k,int(confirmed.sum()),H+q,100*(H+q)/(Z-q)])
