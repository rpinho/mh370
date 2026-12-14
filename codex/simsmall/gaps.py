from native import *
from scipy.ndimage import binary_dilation,binary_erosion
from pyproj import Transformer
def angles(q):
 minr=shp.minimum_rotated_rectangle(shp.MultiPoint(q))
 a=np.array(minr.exterior.coords)
 v=np.diff(a,axis=0)
 lengths=norm(v);j=lengths.argmax()
 return lengths[j],lengths.min(),np.degrees(np.arctan2(*v[j]))%180
def examine():
 results=[]
 for n,x,y in candidates():
  if n not in ['C3','C5','C6','C7','C8','C9','C10','C11']:continue
  radius=1500 if n in ['C3','C5','C6','C8']else 750
  L,T,dx,dy,v=get(x,y,radius)[3]
  j=round((x-L)/dx-.5);i=round((T-y)/dy-.5)
  # Go Phoenix is the only layer surrounding these centers within the inspected minimum.
  z,k=label(v==0,np.ones((3,3)))
  mask=z==z[i,j]
  for digits in [4,8]:
   if digits==4:
    z,k=label(v==0);mask=z==z[i,j]
   else:
    z,k=label(v==0,np.ones((3,3)));mask=z==z[i,j]
   u,w=np.nonzero(mask)
   tf=Transformer.from_crs(4326,f'+proj=aeqd +lat_0={y} +lon_0={x} +datum=WGS84 +units=m',always_xy=True)
   X,Y=tf.transform(L+(w+.5)*dx,T-(u+.5)*dy)
   ex=g.inv(x,y,x+dx,y)[2];ny=g.inv(x,y,x,y-dy)[2]
   hit=(mask[[0,-1]].any()or mask[:,[0,-1]].any())
   area=ex*ny*mask.sum();width,height,heading=angles(np.stack([X,Y],1))
   core=binary_erosion(mask,iterations=3).sum()/mask.sum()
   rim=binary_dilation(mask,iterations=2)&~mask
   perimeter=(np.count_nonzero(np.diff(mask,axis=0))*ex+np.count_nonzero(np.diff(mask,axis=1))*ny)
   delta=nd=distance_transform_edt(mask,sampling=(ny,ex))
   ii,jj=np.unravel_index(delta.argmax(),mask.shape)
   visible=100*(v[rim]>0).mean()
   results.append(dict(n=n,adj=digits,open=int(hit),area=area/1e6,length=width,width=height,az=heading,fill=area/(width+ex)/(height+ny),perimeter=perimeter,inner15=core,halo=visible,peak=delta.max(),px=L+(jj+.5)*dx,py=T-(ii+.5)*dy,centerX=x,centerY=y))
   print(n,digits,int(hit),np.round([area/1e6,width,height,heading,area/(width+ex)/(height+ny),core,visible,delta.max()],4))
 save('shapes',results)
if __name__=='__main__':examine()
