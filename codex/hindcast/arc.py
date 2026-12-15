from trajectory import *
import sys
sys.path.insert(0,'../timing')
from timing import pair,Case,nearest
def arc():
 # Sample every .02 degree of latitude on nominal arc. Offsets along local normals, every 5 NM.
 rows=[]
 for j in range(1650,1801):
  y=-j/50
  x=pair(y,Case())[0]
  azi=G.inv(x,y,pair(y+.001,Case())[0],y+.001)[0]
  for off in range(-25,26,5):
   xx,yy,_=G.fwd(x,y,azi+90,off*1852.)
   for l in [0,.012,.03]:rows.append([y,off,xx,yy,l])
 a=np.array(rows);q=run(a[:,2:4],a[:,4])
 assert np.all(np.isfinite(q))
 d=measure(q)
 np.savetxt('grid.csv',np.column_stack((a,q,d)),fmt='%.6f',delimiter=',',header='arc_lat,offset_nm,lon0,lat0,windage,lon,lat,nearest_km,level5_km,scene1_km,scene2_km,scene3_km,scene4_km',comments='')
 for windage in (0,.012,.03):
  for radius in [10,25]:
   ok=(a[:,4]==windage)&(d[:,1]<radius)
   band=np.unique(a[ok,0]);print(windage,radius,ok.sum(),len(band),band.min(initial=0),band.max(initial=-90))
def reverse():
 cp=np.repeat(coords,3,axis=0);f=np.tile([0,.012,.03],len(coords))
 q=run(cp,f,end,start)
 assert np.isfinite(q).all()
 err=dist(cp,run(q,f))
 with open('backward.csv','w') as file:
  wr=csv.writer(file);wr.writerow('object origin windage lon0 lat0 arc_offset_nm roundtrip_km'.split())
  for r,wind,o,e in zip([o for o in obs for i in range(3)],f,q,err):
   wr.writerow([r['id'],r['origin'],wind,*o.round(6),round(nearest(o,Case())[0],4),round(e,5)])
 print('backward roundtrip max',max(err))
if __name__=='__main__':arc();reverse()
