from radio import *
from tests import independent
def metrics(x,y,q,v):
 b,f=np.stack([exact(x,y,q,v,ep)for ep in ('hermite','linear')],-2)
 timing=abs(margins(b)).max((1,2,3))
 return timing,f
def test():
 t,a,s,k,q,v=testbase()
 line=q.copy()
 for key,p in data():
  if key not in k:continue
  end=p[-1]-p[-2]
  horiz=-end[:2]*p[-1,2]/end[2]
  assert end[2]<0
  print('continuation',key,norm(horiz))
  line[k==key]-=rotate(np.broadcast_to([*horiz,0.],(len(k),3)),a,s)[k==key,None,:]
 out=[];off=[];rng=np.random.default_rng(891942)
 for n,x,y in rows():
  normal=unit(state(-30.584,'hermite')[0]-vec(x,y,0))
  az=np.degrees(np.arctan2(*inner(normal,frame(x,y))[:2]))
  u,w,_=g.fwd(x,y,az,2000)
  for mode,X,Y,Q in [('zero',x,y,q),('linear',x,y,line),('inward',u,w,q)]:
   z,f=metrics(X,Y,Q,v)
   for narrow in (False,True):
    h=freq(f.max(1),f.min(1),narrow)
    merit=np.maximum(z,h/25+1)
    i=np.argmin(merit)
    ok=(merit<=1)
    out.append(dict(id=n,mode=mode,narrow=narrow,pass_count=sum(ok),unmirrored=sum(ok&(s>0)),best_case=k[i],time_s=t[i],angle=a[i],sign=s[i],bto_z=z[i],freq_slack=-h[i]))
    if not ok.any() or n not in (671,674,1357):continue
    for j in (0,1):
     xx,yy,hh=Q[i,j]
     lx,ly,_=g.fwd(X,Y,np.degrees(np.arctan2(xx,yy)),np.hypot(xx,yy))
     for l,ep in enumerate(['hermite','linear']):
      b0,f0=independent(*[np.array([val])for val in (lx,ly,hh)],v[i,j][None,:],j,ep)
      b1,f1=exact(X,Y,Q[i:i+1],v[i:i+1],ep)
      assert abs(b0[0]-b1[0,j])<1e-6 and abs(f0[0]-f1[0,j])<1e-6
    for lo,hi in [(0,120),(500,15000)]:
     d=np.sqrt(rng.uniform(lo**2,hi**2,4096));ang=rng.uniform(0,360,len(d))
     px,py,_=g.fwd(*np.broadcast_arrays(X,Y,ang,d))
     z1,F=metrics(px,py,np.broadcast_to(Q[i],(len(d),2,3)),np.broadcast_to(v[i],(len(d),2,3)))
     def count(M):return sum((z1<=1)&(freq(M.max(1),M.min(1),narrow)<=0))
     assert count(F[:,:,::-1])==0
     off.append(dict(id=n,mode=mode,narrow=narrow,low_m=lo,high_m=hi,passed=count(F),reversed=count(F[:,:,::-1]),total=len(d)))
 save('witnesses',out)
 if off:save('shifts',off)
if __name__=='__main__':test()
