from timing import *
from scipy.ndimage import binary_erosion
from PIL import ImageDraw
from itertools import product
def corr(x,y):return round(np.corrcoef(x,y)[0,1],5)
def render(t,y,w):
 i=Image.new('RGB',(886,570),'white');pen=ImageDraw.Draw(i)
 xy=np.rint(np.column_stack([where(t),506-464*y])).astype(int)
 pen.line([tuple(z)for z in xy],fill='red',width=w,joint='curve')
 return np.asarray(i).astype(int)
def analyze():
 t,sites=grid();a=image(266);c=columns(a);r=image(268)
 idxs=np.zeros(len(t),int);wider=idxs.copy()
 for i,(lo,hi)in enumerate(windows):
  idxs[(t>lo+2)&(t<hi-1)]=1+i
  wider[(t>lo)&(t<hi+1)]=1+i
 w=idxs>0
 times=t[w]
 data=sites[0][-1][w,1];m=np.linalg.norm(data,axis=-1)
 z=sample(c,times)
 u=z[:,0]
 print('nearest ink correlation',corr(m,np.clip(m,z[:,1],z[:,2])))
 for s in [-1,1]:
  y=np.where(s*(m-m.mean())>0,z[:,2],z[:,1]);print('adversarial endpoint correlation',s,corr(m,y))
 for col in [0,1,2]:
  print('corr to plotted center/lower/upper',col,corr(m,z[:,col]))
 grad=np.concatenate([np.abs(np.gradient(u[idxs[w]==i]))for i in [1,2]])
 print('corr ink width to center slope, model speed, center speed',corr(grad,z[:,6]),corr(m,z[:,6]),corr(u,z[:,6]))
 for stroke in [4,5]:
  for desc,speed in [('BRAN',m),('traced',u)]:
   ink=columns(render(times,speed,stroke))
   tv=sample(ink,times,allow_missing=True)
   keep=np.isfinite(tv[:,0]);q=tv[keep]
   print('retrace',desc,stroke,len(q),'width 5/50/95',np.round(np.percentile(q[:,6],[5,50,95]),2),'corr with input',corr(q[:,0],speed[keep]),'corr model',corr(q[:,0],m[keep]))
 for r0 in [1,2]:
  gy,gx=np.mgrid[-r0:r0+1,-r0:r0+1];disk=(gx*gx+gy*gy<=r0**2)
  red=a[:,:,0];mask=(red>=200)&((red-a[:,:,1:].max(-1))>=130)
  d=binary_erosion(mask,structure=disk)
  k=columns(np.where(d[:,:,None],np.array([255,0,0]),255))
  tv=sample(k,times,allow_missing=True);good=np.isfinite(tv[:,0])
  print('erosion valid, radius, median width, center SD vs original, corr model',sum(good),r0,round(np.median(tv[good,6]),3),round(np.std(tv[good,0]-u[good]),5),corr(tv[good,0],m[good]))
 totals=[]
 for dx,dy,s in product([-1,0,1],[-1,0,1],[40,65,95]):
  f=rose(r,(227+dx,208+dy),s);f/=f.sum()
  totals.append([f[12],f[4],f[[3,4,5,11,12,13]].sum()])
 print('rose normalized west east axial range',np.round(np.percentile(totals,[0,50,100],axis=0),4))
 for j,site in enumerate(sites[:4]):
  for d in [1,0]:
   for k,name in [(w,'trim'),(wider>0,'all'),(idxs==1,'first'),(idxs==2,'second')]:
    if j!=0 and name!='trim':continue
    v=site[-1][k,d]
    angle=np.degrees(np.arctan2(v[:,1],v[:,0]))
    bw=np.mean(np.abs(np.abs(angle)-180)<11.25);be=np.mean(np.abs(angle)<11.25)
    both=np.mean(np.abs(v[:,1])<abs(v[:,0])*np.tan(np.radians(33.75)))
    print(j,d,name,'west east axis',np.round([bw,be,both],4))
if __name__=='__main__':analyze()
