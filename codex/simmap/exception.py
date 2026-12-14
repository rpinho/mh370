from project import *
from scipy.optimize import minimize
from features import view
def vectors(p,m,t,theta,sign):
 f,v,_,_=curve(p,m)
 times=t[:,None]+delay*np.arange(2)
 q=f(times);q[...,:2]-=p[-1,:2]
 return rotate(q,theta[:,None],sign[:,None]),rotate(v(times),theta[:,None],sign[:,None])
def examples():
 p=dict(data())[5];out=[]
 for tag,grp,x,y in sites():
  if tag not in ['N11838','B','N7166','N12062']:continue
  d=unit(state(-30.584,'hermite')[0]-vec(x,y,0))
  angle=np.degrees(np.arctan2(*(-inner(d,frame(x,y))[:2])))
  for ep in ['hermite','linear']:
   for m in ['cub','pch','s1','s2','s4']:
    times=np.arange(1798.5,1801.,.01)
    t,a=np.meshgrid(times,np.arange(0.,720.,1.))
    t=t.ravel();a=a.ravel();s=np.where(a>=360,-1,1)
    q,v=vectors(p,m,t,a,s)
    xx,yy,_=g.fwd(x,y,angle,2000)
    b,f=exact(xx,yy,q,v,ep)
    e=abs(margins(b)).max(-1)
    h=freq(f,f)
    for cal in [0,1]:
     for level in [1,2]:
      score=np.maximum((e[:,cal]-level)*30,h)
      i=np.argmin(score)
      out.append(dict(tag=tag,ep=ep,m=m,cal='AB'[cal],scale=level,n=(score<=0).sum(),margin=score[i],angle=angle,t=t[i],theta=a[i]%360,sign=s[i],b0=b[i,0],b1=b[i,1],f0=f[i,0],f1=f[i,1],narrow=freq(f[i],f[i],True)))
   best=min((q for q in out if q['tag']==tag and q['cal']=='A'and q['ep']==ep and q['scale']==1),key=lambda q:q['margin'])
   print(best,flush=True)
 save('examples',out)
if __name__=='__main__':examples()
