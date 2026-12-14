from model import *
import shapely as sh,json
from shapely.geometry import shape
def features(name):return json.load(open(src/(name+'.geojson')))['features']
A=features('areas')
B=features('oi_coverage')
def union(features,key,match):
    source=[shape(f['geometry']) for f in features if f['properties'][key] in match]
    return sh.union_all(source)
layers={'web18':union(A,'group',['oi2018']),'web25':union(A,'group',['ops']),
        'other18':union(B,'layer',['oi2018']),'other25':union(B,'layer',['oi2025p0','oi2025p1','oi2025p2'])}
def distance(site,poly):
    # Preserve native GeoJSON line segments with dense sampling and WGS84 inverse distance.
    x,y=site
    lists=sh.get_parts(sh.boundary(poly))
    pieces=[sh.get_coordinates(q) for q in lists]
    start=np.vstack([a[:-1] for a in pieces])
    end=np.vstack([a[1:] for a in pieces])
    # Short segments, so unique local minimum. Check all edges by vectorized ternary search.
    def d(f):
        pts=start+(end-start)*f[:,None]
        return g.inv(*np.broadcast_arrays(x,y,*pts.T))[2]
    lo=np.zeros(len(start));hi=lo+1
    for i in range(50):
        a=(2*lo+hi)/3
        b=(lo+2*hi)/3
        test=d(a)<d(b)
        lo=np.where(test,lo,a);hi=np.where(test,b,hi)
    nearest=np.min(d(.5*(lo+hi)))
    return (-1 if sh.contains_xy(poly,x,y)else 1)*nearest
rows=[]
for r in read('distances'):
    id=int(r['id']);small=np.inf
    for key,area in layers.items():
        d=distance(pts[id],area)
        original=float(r[key])*1000
        rows.append([id,key,d,original,d-original])
        small=min(small,d)
    for width in [2,5]:
        assert (small>width*1000)==(r[f'all_outside_{width}km']=='True')
save('outline','id outline geographic_m projected_m change_m',rows)
print('GeoJSON test max abs difference m',round(max(abs(r[-1]) for r in rows),3),'flags agree')
