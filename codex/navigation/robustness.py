"""Secondary sensitivity check to buffer, fragment selection, and arc measurement."""
import numpy as np
from gaps import *
from navigation import cross
import hashlib
for f,h in [('atsb_coverage','80fc16f515ddd70369e3784c72936acc7ab0416bd30366e5ed23e074f6e96858'),('oi_coverage','59a284793ed72f0d586956ad25dc896d0a4e2dfb531d5d4da933c4beb7f89d0b')]:
    assert hashlib.sha256((m/(f+'.geojson')).read_bytes()).hexdigest()==h
box=p(sh.segmentize(sh.box(86,-36,103,-33),.01))
east=sh.Polygon([*line().coords,p(sh.Point(110,-37.5)).coords[0],p(sh.Point(110,-31.5)).coords[0]])
rows=[]
for b in [0,1,2,3,4]:
    pre=box.difference(cover.buffer(b*1000,quad_segs=36))
    for h,e in [(10000,-60),(10000,-22),(10000,0),(10000,60),(5000,0)]:
        al=line(h,e)
        sub=pre.intersection(al.buffer(25*1852))
        inn=sub.difference(east);ext=sub.intersection(east)
        rows.append([b,h,e,inn.area/1e6,ext.area/1e6,max(g.area for g in sh.get_parts(inn))/1e6,max(g.area for g in sh.get_parts(ext))/1e6])
        if e in (0,-22) and h==10000:print(*np.round(rows[-1],2))
save('robustness','buffer_km h_m shift_us inner_km2 outer_km2 largest_inner_km2 largest_outer_km2',rows)
for x,y in [(91.25,-35.68),(92.78,-35.61),(92.34,-35.94),(92.64,-35.72)]:
    assert abs(line().distance(p(sh.Point(x,y)))/1000-abs(cross(x,y)))<.025
