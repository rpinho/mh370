from texture import *
from pyproj import Transformer
known=np.array([[185,313,377,324],[77,185,278,174],[999,190,1065,157],[1017,567,1143,440],[454,210,648,176],[867,86,931,88],[783,507,874,407]])
def fit(x,y):return np.linalg.lstsq(np.c_[x,np.ones(len(x))],y,rcond=None)[0]
def reg(m,x):return np.asarray(x)@m[:2]+m[2]
def reverse(m):return np.linalg.inv(np.c_[m,[0,0,1]])[:,:2]
def tran(x,kind,inv=False):
 p=np.asarray(x)
 if kind=='eq':return p
 t=Transformer.from_crs(4326,int(kind),always_xy=True)
 if inv:return np.stack(t.transform(p[...,0]*1e3,p[...,1]*1e3,direction='INVERSE'),axis=-1)
 return np.stack(t.transform(p[...,0],p[...,1]),axis=-1)*1.e-3
def first(kind):return fit(tran(known[:,2:]*[1/30,-1/30]+[78,-20],kind),known[:,:2])
def coords(m,kind):
 small=np.mgrid[:742:6,:1129:6][::-1].transpose(1,2,0)
 p=tran(reg(reverse(m),small),kind,True)
 return ((p-[78,-20])*[60,-60]).astype('f4')
def terrain(src,m,kind,shade='nw'):
 p=coords(m,kind)
 q=ndi.zoom(p,(6,6,1),order=1,grid_mode=True,mode='nearest')[:742,:1129]
 # undo zoom half-pixel error
 q=np.roll(np.roll(q,-2,axis=0),-2,axis=1)
 z=cv2.remap(src,q,None,cv2.INTER_LINEAR)
 dy,dx=np.gradient(ndi.gaussian_filter(z,.8))
 v={'nw':dx+dy,'ne':dy-dx,'se':-dx-dy,'sw':dx-dy,'up':z,'down':-z}[shade]
 return norm(v).astype('f4')
def cor(img,ref,mask,width,rad,pitch):
 points=[]
 for i in range(width+rad,742-width-rad,pitch):
  for j in range(width+rad,1129-width-rad,pitch):
   if mask[i-width:i+width,j-width:j+width].mean()<.995:continue
   z=img[i-width:i+width,j-width:j+width]
   v=ref[i-width-rad:i+width+rad,j-width-rad:j+width+rad]
   c=cv2.matchTemplate(v,z,cv2.TM_CCOEFF_NORMED)
   y,x=np.unravel_index(c.argmax(),c.shape)
   points.append((j,i,x-rad,y-rad,c[y,x],c[rad,rad]))
 return np.array(points)
def run():
 A=norm(img.mean(2)).astype('f4')
 for source in ['eto','gmt']:
  x=np.load('base.npz')[source]
  for kind in ['32746','32747','32748','3857','eq']:
   m=first(kind)
   print(source,kind,'init',np.round(m.ravel(),3))
   for shade in ['nw','ne','se','sw','up','down']:
    b=terrain(x,m,kind,shade)
    t=cor(A,b,train,21,32,28)
    print(shade,len(t),np.round(np.quantile(t[:,4],[.1,.5,.95]),2),np.round(np.median(t[t[:,4]>=.4,2:4],axis=0),1),sum(t[:,4]>.4))
if __name__=='__main__':run()
