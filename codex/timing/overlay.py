"""Optional exact comparison to earlier 33–36 S reconstruction."""
import sys
sys.path.insert(0,'../navigation')
from gaps import sh,cover,p,line
from timing import pair,save,Case,replace,np
box=p(sh.segmentize(sh.box(86,-36,103,-33),.01))
east=sh.Polygon([*line().coords,p(sh.Point(110,-37.5)).coords[0],p(sh.Point(110,-31.5)).coords[0]])
areas={b:box.difference(cover.buffer(b*1000,quad_segs=36)) for b in (0,1,2,3,4)}
rows=[]
base=Case()
for label,q,z in [('first',replace(base,both=False),0),('pair',base,0),('minus',base,-1),('plus',base,1),
    ('southwest',replace(base,track=225),0),('southeast',replace(base,track=135),0),
    ('low',replace(base,h=5000),0),('high',replace(base,h=11500),0),
    ('clock',replace(base,step=7812.5),0),('positive',replace(base,rho=.5),0),
    ('negative',replace(base,rho=-.5),0)]:
    arc=p(sh.LineString([(pair(-i/100,q,z)[0],-i/100) for i in range(3150,3751)]))
    for w in [15,25]:
        strip=arc.buffer(w*1852)
        for b,region in areas.items():
            part=region.intersection(strip)
            v=[part.difference(east).area/1e6,part.intersection(east).area/1e6]
            rows.append([label,z,w,b,*v])
            if w==25 and b==2: print(label,np.round(v,3))
save('overlay','case shift_z width_nm buffer_km inward_km2 outward_km2',rows)
