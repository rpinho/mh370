"""Earliest straight-line arrival anywhere outside the public survey estimates."""
import sys
sys.path.insert(0,'../joint')
from masks import prior,later,official,box
from gaps import p,sh,rev
from timing import Case,pair,replace,save,geo,nearest
from shapely.ops import nearest_points
import numpy as np
from functools import lru_cache
duration=88.557
@lru_cache(None)
def locus(case,z,per=100):
    return p(sh.LineString([pair(-i/per,case,z)[1:3] for i in range(32*per,37*per+1)]))
def masks():
    base=sh.union_all([prior,official('dt'),official('dh')]).intersection(box.buffer(5000))
    allold=base.union(official('ph'))
    for name,old,l in [('strict',allold,5000),('edge',base,5000),('nominal',allold,0),('maps',prior,0),('wide',allold.buffer(1000),5000)]:
        yield name,box.difference(old).difference(later.buffer(l,quad_segs=24))
def stats(shape,line,case,z):
    a,b=nearest_points(line,shape)
    x,y=rev.transform(b.x,b.y)
    direct,_=nearest((x,y),case,z,True)
    nm=abs(direct)
    return [nm,3600*nm/duration,3600*nm/500-duration, x,y,
        shape.intersection(line.buffer(1852*500*duration/3600,quad_segs=50)).area/1e6,
        nm*1852-a.distance(b)]
def main():
    grids=list(masks())
    rows=[]
    for alt in [10000,5000,11500]:
        for track in [180,135,225]:
            q=replace(Case(),track=track,h=alt)
            for z in [0,-1,1,-2,2]:
                line=locus(q,z)
                for name,mask in grids:
                    row=stats(mask,line,q,z)
                    rows.append([name,alt,track,z,*row])
                    if alt==10000 and track==180: print(name,z,*[round(i,3) for i in row],flush=True)
    save('straight','mask alt_m heading z nm min_kt slack_needed_s lon lat area_km2 projection_error_m',rows)
if __name__=='__main__':main()
