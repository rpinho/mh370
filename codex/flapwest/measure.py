import numpy as np, west as w,shapely as sh
from pathlib import Path
import csv
areas=[(110,-36,124,-18),(110,-35,124,-20)]
def shore():
 with open('length.csv','w')as f:
  out=csv.writer(f,lineterminator='\n')
  out.writerow(['bounds','type','ring_count','shore_km'])
  rings=[sh.LineString(p)for p in np.split(w._xy,w._indices[:-1])]
  for b in areas:
   bb=sh.box(*b)
   for mode,r in [('mainland',rings[:1]),('islands',rings[1:])]:
    lines=[i.intersection(bb)for i in r if i.intersects(bb)]
    out.writerow([str(b),mode,len(lines),f'{sum(w._g.geometry_length(i) for i in lines)/1000:.3f}'])
def cellareas(y,h):
 a,e=6378.137,np.sqrt(w._g.es)
 def F(lat):
  u=np.sin(np.deg2rad(lat))
  return .5*(u/(1-(e*u)**2)+np.arctanh(e*u)/e)
 return a*a*(1-e**2)*np.deg2rad(h)*(F(y+h/2)-F(y-h/2))
def area():
 with open('area.csv','w')as f:
  out=csv.writer(f,lineterminator='\n')
  out.writerow(['bounds','cells_per_degree','water_km2','radius_km','near_mainland_km2','near_island_km2','near_either_km2','island_extension_km2'])
  for n in (48,96,192):
   a=np.zeros((2,3,4))
   x=110+(np.arange(n*14)+.5)/n
   ys=-36+(np.arange(n*18)+.5)/n
   for i in range(0,len(ys),96):
    y=ys[i:i+96,None];sea=~w.on_land(x,y);weight=cellareas(y,1/n)*sea
    d={m:w.distance_km(x,y,m)for m in ('mainland','islands')}
    for j,b in enumerate(areas):
     k=weight*((y>b[1])&(y<b[3]))
     for l,r in enumerate((10,50,100)):
      u,v=d['mainland']<=r,d['islands']<=r
      a[j,l]+=[k.sum(),k[u].sum(),k[v].sum(),k[u|v].sum()]
   for j,b in enumerate(areas):
    for l,r in enumerate((10,50,100)):
     water,m,i,union=a[j,l]
     out.writerow([b,n,round(water,2),r,*[round(z,2)for z in (m,i,union,union-m)]])
   f.flush()
if __name__=='__main__':shore();area()
