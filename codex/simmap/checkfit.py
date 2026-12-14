from positive import *
from scipy.optimize import differential_evolution
def optimize():
 out=[]
 for tag,grp,x,y in sites():
  if tag not in ['N11838','A','B','N12062','N7166']:continue
  ep='hermite'
  d=unit(state(-30.584,ep)[0]-vec(x,y,0))
  ang=np.degrees(np.arctan2(*(-inner(d,frame(x,y))[:2])))
  X,Y,_=g.fwd(x,y,ang,2000)
  for k in [4,5]:
   p=dict(data())[k]
   for m in ['s2','cub']:
    f,v,a,b=curve(p,m)
    def goal(z,fields=False):
     t,theta=z
     q=f(t+delay*np.arange(2));q[:,:2]-=p[-1,:2]
     w=v(t+delay*np.arange(2));sign=1 if theta<360 else -1
     bt,hz=exact(X,Y,rotate(q,theta,sign)[None],rotate(w,theta,sign)[None],ep)
     zz=abs(margins(bt)).max()
     margin=freq(hz,hz)[0]
     if fields:return dict(tag=tag,k=k,m=m,t=t,theta=theta%360,sign=sign,b0=bt[0,0],b1=bt[0,1],f0=hz[0,0],f1=hz[0,1],az=ang,margin=margin,z=zz)
     return zz+5*max(0,margin+.01)
    left,right=(407,414.5)if k==4 else (1798,1801)
    z=differential_evolution(goal,[(left,min(right,b-delay)),(0,720)],seed=1911,popsize=8,tol=.00025,polish=False,maxiter=30)
    out.append(goal(z.x,True));print(out[-1],flush=True)
 save('optimized',out)
if __name__=='__main__':optimize()
