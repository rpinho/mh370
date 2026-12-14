from test import *
def run():
 g=m.geod;total=0;passed=0
 for case,p in dataset():
  for width in [1,2,4]:
   f=data(case,p,width,'spline')
   if not f:continue
   t=np.mean(np.array([r[3:5]for r in f]),axis=1)
   ts=t[None,:]+np.array([0,lag])[:,None]
   knots=np.arange(len(p)-width)+width/2
   pos=interp(np.arange(len(p)),p,ts);v=interp(knots,(p[width:]-p[:-width])/width,ts)
   delta=pos[:,:,:2]-p[-1,:2];a=np.arctan2(*delta.transpose(2,0,1))/m.D
   dist=norm(delta)
   theta=np.arange(0,360,10)
   ang=a[:,:,None]+theta
   bcast=lambda x:np.broadcast_to(x,ang.shape).copy()
   x,y,_=g.fwd(bcast(centre[0]),bcast(centre[1]),ang,bcast(dist[:,:,None]))
   t=np.array([m.t0,m.t1])[:,None,None]
   h=bcast(pos[:,:,2,None])
   b=m.timing(t,x,y,h)
   vel=norm(v[:,:,:2])[:,:,None]
   hd=np.arctan2(v[:,:,0],v[:,:,1])[:,:,None]/m.D+theta
   freq=m.frequency(t,x,y,h,vel/m.K,hd,-38,down=-v[:,:,2,None])
   z=np.array([m.tm(i,j)for i,j in zip(*b)])
   eh=np.maximum.reduce([abs((b[0]-18400)/63),abs((b[1]-18380)/43),abs((b[0]-18422)/94),abs((b[1]-18387)/30)])
   assert np.all(z>=eh-1e-9)
   cap=upper(np.moveaxis(dist,0,-1),np.moveaxis(pos[:,:,2],0,-1),frame(*centre,'spline'))
   assert np.all(b<=cap.T[:,:,None])
   ok=m.match(*freq,13,True)|m.match(*freq,13,False)
   total+=z.size;passed+=np.sum((z<=2)&ok)
   print(case,width,z.size,'min scale',round(z.min(),4),'frequency matches',sum(ok.ravel()),'joint minimum',round(z[ok].min(initial=9999),4))
 print(total,passed)
if __name__=='__main__':run()
