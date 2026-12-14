from overlay import *
import shapely as sh
import json
from scipy.ndimage import label
def main():
 rs=[r for r in e.read('mapped.csv')if int(r['display_1km'])!=136]
 assert len(rs)==4
 xc,yc=89.90,-38.01
 mesh=np.arange(-4000,4001,25)
 dx,dy=np.meshgrid(mesh,mesh)
 x,y,_=c.g.fwd(dx*0+xc,dx*0+yc,np.rad2deg(np.arctan2(dx,dy)),np.hypot(dx,dy))
 with chdir(base/'southmask'):
  scan=load();q=scan(x.ravel(),y.ravel())
 no=~q['display'].reshape(x.shape);groups,n=label(no,structure=np.ones((3,3)))
 print('blank nodes',no.sum(),'groups',n)
 out=[]
 for i in range(n):
  hit=groups==(i+1);touch=hit[0,:].any()or hit[-1,:].any()or hit[:,0].any()or hit[:,-1].any()
  out.append(dict(group=i+1,n=int(hit.sum()),contact_edge=int(touch),west=x[hit].min(),east=x[hit].max(),south=y[hit].min(),north=y[hit].max(),**{k:int(z[hit.ravel()].sum())for k,z in q.items()}))
 print(out[:10])
 if out:e.write('adjacent',out)
 out=[]
 for r in rs:
  lon=float(r['lon']);lat=float(r['lat']);d=c.g.inv(x*0+lon,y*0+lat,x,y)[2]
  k=np.argmin(np.where(no,d,np.inf));m=(no&(d<=1000)).ravel()
  out.append(dict(i=r['i'],nearest_m=d.ravel()[k],blank_x=x.ravel()[k],blank_y=y.ravel()[k],group=groups.ravel()[k],n=int(m.sum()),**{k:int(z[m].sum())for k,z in q.items()}))
 e.write('adjacent_points',out)
 print(out)
if __name__=='__main__':main()
