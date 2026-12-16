import numpy as np,csv
from scipy.ndimage import map_coordinates
def track(site,deg,dx,dy,anchor):
 f=np.load('map%d.npz'%site)
 i,j,sx,sy=f['meta'];c=np.cos(np.radians(deg));s=np.sin(np.radians(deg))
 y,x=np.mgrid[-240:528,-460:700]
 u,v=3*(x-anchor[0]+dx),3*(y-anchor[1]+dy)
 a=map_coordinates(f['a'].astype(float),[j-(c*u+s*v)/sy,i+(-c*u+s*v)/sx],order=1,cval=np.nan)
 return a
if __name__=='__main__':
 a=track(41,45,-1,-2,(32,116))
 print('profile')
 print(np.array([(i*20-460,j)for i,j in enumerate(np.rint(np.mean(a[272:490,:].reshape(218,-1,20),axis=(0,2))))],int).T)
 with open('edge.csv','w')as t:
  w=csv.writer(t);w.writerow('start end edge contrast flag left1 right1 left2 right2'.split())
  for y in range(-192,480,32):
   b=a[y+240:y+272,:].mean(axis=0)
   assert np.isfinite(b).all()
   def find(l,h,direction=1):
    delta=np.array([(b[460+i-6:460+i].mean()-b[460+i:460+i+6].mean())for i in range(l,h+1)])
    k=np.argmax(direction*delta)
    return l+k,delta[k]
   xx,delta=find(75,185)
   q=[find(*u)[0]for u in [(-295,-202,-1),(-185,-110),(240,320,-1),(350,415)]]
   z=[y,y+32,xx,round(float(delta),2),int(delta>=15),*q]
   print(*z);w.writerow(z)
