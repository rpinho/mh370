"""Separating directions give necessary conditions for any arrival in the remaining area."""
from earliest import *
from math import radians
from scipy.integrate import quad
from math import cos
from shapely.geometry import box as square
def reach(head,rate,phi,floor,t=duration,ceiling=500):
    # Turn towards each tested direction as quickly as allowed.
    a=np.deg2rad(abs((phi-head+180)%360-180))
    w=radians(rate)
    f=np.maximum(0,a-w*t)
    integral=(np.sin(a)-np.sin(f))/w+np.maximum(0,t-a/w)
    adverse=(np.sin(np.maximum(a,np.pi/2))-np.sin(np.maximum(f,np.pi/2)))/w
    return np.maximum(0,(ceiling*integral+(floor-ceiling)*adverse)*1852/3600)
def geometry(poly,line,pitch):
    # Any possible start must be in the rectangle enlarged by the distance budget.
    x1,y1,x2,y2=poly.bounds
    r=500*duration*1852/3600+100
    starts=line.intersection(square(x1-r,y1-r,x2+r,y2+r))
    ends=sh.get_coordinates(poly.convex_hull)
    pts=sh.get_coordinates(starts.convex_hull)
    ang=np.arange(0.,360.,pitch) if pitch>=.1 else np.arange(316.,318.,pitch)
    unit=np.vstack((np.sin(np.deg2rad(ang)),np.cos(np.deg2rad(ang))))
    return ang,(ends@unit).min(axis=0)-(pts@unit).max(axis=0)
def examine(name,mask,q,z,per=100,pitch=.1):
    line=locus(q,z,per)
    # 24 km exceeds the speed budget by >1 km, guard against polygon approximation.
    targets=mask.intersection(line.buffer(24000,quad_segs=100))
    if targets.is_empty:return []
    angles,req=geometry(targets,line,pitch)
    rows=[]
    for rate in [1,2,3,4,6]:
        for floor in [0,200,473]:
            lim=reach(q.track,rate,angles,floor)
            i=np.argmax(req-lim)
            rows.append([name,q.h,q.track,z,rate,floor,targets.area/1e6,angles[i],req[i],lim[i],req[i]-lim[i]])
    return rows
def main():
    regions=dict(masks())
    rows=[]
    for h in [10000,5000,11500]:
        for track in [180,135,225]:
            q=replace(Case(),h=h,track=track)
            for z in [-1,0,-2]:
                for name in ['strict','edge']:
                    rows.extend(examine(name,regions[name],q,z))
    save('turn','mask alt_m heading z degrees_s floor_kt screened_km2 direction required_m available_m shortfall_m',rows)
    for r in rows:
        if r[0]=='strict' and r[2]==180 and r[1]==10000 and r[5]==200:print(np.round(r[1:],2))
if __name__=='__main__':main()
