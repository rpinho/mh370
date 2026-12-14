"""Conditional first-addition diagnostic of fixed-distance ship masks."""
from survey import *
from shapely.geometry import LineString,MultiPoint
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
T0=datetime(2026,1,1,tzinfo=timezone.utc)
CUM=7236.40
PEAK=870.91
@lru_cache
def get():
    return [(round((t-T0).total_seconds()/3600),xy(lon,lat)) for i,t,lon,lat in positions() if i==3]

def window(kind,s,e,zone):
    # closed endpoints for polyline. Half-open for hourly fixes
    pts=[p for hour,p in get() if 24*(s-1)<=hour+zone<24*e+(kind=='line')]
    assert len(pts)==24*(e-s+1)+(kind=='line')
    return (LineString if kind=='line' else MultiPoint)(pts)
def fit(case):
    kind,s,zone=case
    before=window(kind,s,13,zone)
    day=window(kind,14,14,zone)
    after=window(kind,15,15,zone)
    target=window(kind,s,15,zone)
    def mask(geom,r):return geom.buffer(r,quad_segs=24)
    lo,hi=1.,14.
    a=mask(target,lo).area
    b=mask(target,hi).area
    assert a<CUM<b
    for _ in range(22):
        mid=lo+(hi-lo)*(CUM-a)/(b-a)
        v=mask(target,mid).area
        if abs(v-CUM)<.001:break
        if v>CUM:hi,b=mid,v
        else:lo,a=mid,v
    m1,m2,m3=(mask(x,mid) for x in (before,day,after))
    new=m2.difference(m1).area
    assert abs(new+m1.area-m1.union(m2).area)<.005
    assert abs(m1.union(m2).union(m3).area-CUM)<.1
    assert abs(v-CUM)<.005
    return [kind,s,zone,*[round(x,4) for x in (mid,v,m2.area,new,PEAK-new)]]
if __name__=='__main__':
    with ProcessPoolExecutor(max_workers=4) as pool:
        data=list(pool.map(fit,[(k,s,t) for k in ('line','hourly') for s in (0,1,6) for t in range(9)]))
    with open('moments.csv','w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['mask','start_day_0_is_Dec31','utc_plus_h','r_km','total_km2','jan14_alone_km2','jan14_new_km2','jan14_shortfall_km2'])
        w.writerows(data)
    print(min(data,key=lambda x:x[-1]),max(data,key=lambda x:x[-1]))
