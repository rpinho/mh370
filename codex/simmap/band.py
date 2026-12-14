from project import *
from scipy.optimize import brentq
def anchor(y,ep):
 x=contours(y,0,0,ep,18400.)
 az=g.inv(x,y,contours(y+.000001,0,0,ep,18400.),y+.000001)[0]+90
 return x,az
def radial(y,ep,delta):
 x,a=anchor(y,ep)
 def z(k):
  X,Y,_=g.fwd(x,y,a,k)
  return terms(X,Y,0.,0,ep)[0]-18400-delta
 return brentq(z,-85000,85000.)/1000
def band():
 out=[]
 for ep in ['hermite','linear']:
  base=cells(ep)
  for y in np.arange(-40.,-24.9,.5):
   x,az=anchor(y,ep)
   L,U,h,o=orientation_intervals((x,y),ep,base,10,0,0,50000)
   for scale in (1,2):
    low,high=timing(L,U,scale)
    for noise,r in [('weak',h),('ordinary',o)]:
     for i,cal in enumerate(['A','B','both']):
      valid=(r<=0)&(low[...,i]<=high[...,i])
      if not valid.any():continue
      a=low[...,i][valid].min();b=high[...,i][valid].max()
      d=radial(y,ep,a);e=radial(y,ep,b)
      out.append(dict(ep=ep,x=x,y=y,az=az,scale=scale,noise=noise,cal=cal,low=a,high=b,left=d,right=e,tail2left=d-2,tail2right=e+2))
   print(ep,y,[round(out[-4][k],2)for k in ['left','right']],flush=True)
 save('bands',out)
 for noise in ['weak','ordinary']:
  for scale in [1,2]:
   for cal in ['A','B','both']:
    q=[v for v in out if v['scale']==scale and v['noise']==noise and v['cal']==cal]
    print(noise,scale,cal,len(q),[np.round(np.percentile([z[t]for z in q],[0,50,100]),3)for t in ['left','right']])
if __name__=='__main__':band()
