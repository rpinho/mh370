"""Exploratory straight-seam sensitivity in FE0086 and denser nearby controls."""
from sweep import *
def run():
 for name,z,X,Y,lon,lat in rectangles():
  if name=='FE0086':break
 a,b,meta=contacts[name]
 X=(lon-a)*X[1]/(lon[1]-lon[0]);Y=(lat-b)*Y[1]/(lat[1]-lat[0])
 d=scores(z,z>0,X,Y,4.)[1]
 rows=[]
 for u,v in [(0,0),(750,-420),(-1350,-30),(-870,990),(360,-750),(960,-750)]:
  near=d-[u,v];near=near[np.linalg.norm(near,axis=1)<=100]
  for sector in ['both','north','south']:
   strength=-1.
   for alpha in np.arange(38.,64.,.5):
    angle=np.deg2rad(alpha)
    T=np.arange(-260.,261.,5);T=T[np.abs(T)>=110]
    if sector=='north':T=T[T>0]
    if sector=='south':T=T[T<0]
    q=np.arange(-120.,121.,2)[:,None]
    x=u+q*np.cos(angle)+T*np.sin(angle);y=v-q*np.sin(angle)+T*np.cos(angle)
    sample=nd.map_coordinates(z,[(y-Y[0])/(Y[1]-Y[0]),(x-X[0])/(X[1]-X[0])],order=1)
    diff=np.median(sample[5:]-sample[:-5],axis=1)
    j=np.argmax(abs(diff))
    if abs(diff[j])>strength:
     strength=abs(diff[j]);az=alpha;offset=q[j,0]+5
   distances=abs(near[:,0]*np.cos(np.deg2rad(az))-near[:,1]*np.sin(np.deg2rad(az))-offset)
   rows.append(dict(east=u,north=v,sector=sector,az=az,offset=offset,jump=round(strength,1),dark=len(near),within15=(distances<=15).sum(),within30=(distances<=30).sum(),distances=' '.join(str(round(x,1)) for x in distances)))
 save('seams',rows)
if __name__=='__main__':run()
