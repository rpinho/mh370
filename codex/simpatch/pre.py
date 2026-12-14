from level import *
import model as m
def data(i,p,w,ep,bias=0):
 c=constants(ep,500)
 a,b,v,u=cells(p,'w'+str(w),lag)
 gap=envelope(v-u,u,c)[1].max(1)
 rd=(2*c['hi']+c['dz'])*.3048/w+(2*c['hor']+c['dh'])*4*np.sqrt(2)/w
 low=lower(u,ep).min(1)-(c['hor']*4*np.sqrt(2)+(c['hi']+c['dz'])*.3048)/w
 keep=(gap+rd>=132)&(low<=26+bias)
 lims=[]
 for x,y in zip(a[keep],b[keep]):
  # position is piecewise linear, potential extrema at integer samples or endpoints
  samples=np.unique(np.r_[x,y,np.arange(np.ceil(x),y)])
  def cut(dt):
   t=np.r_[samples+dt,np.arange(np.ceil(x+dt),y+dt)]
   pts=interp(np.arange(len(p)),p,t)
   return norm(pts[:,:2]-p[-1,:2]).max(),pts[:,2].min()
  lims.append([i,w,ep,x,y,*cut(0),*cut(lag)])
 return lims
if __name__=='__main__':
 for ep in ['spline','linear']:
  for i,p in dataset():
   f=sum((data(i,p,w,ep)for w in [1,2,4]),[])
   if f:print(ep,i,len(f),'max displ',np.round(np.array(f)[:,[5,7]].astype(float).max(0),1))
