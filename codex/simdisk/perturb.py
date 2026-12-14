from clocktest import *
def run():
 best=[]
 p=dict(data())[4]
 for w in (1,2,4):
  for amp in [0,.4,.49]:
   v=variation(p,w,409.23,amp)
   f,u,*_=curve(v,'s'+str(w))
   t,angle=np.meshgrid(np.arange(409.17,409.27,.0005),np.arange(10.,32.,.25))
   t=t.ravel();angle=angle.ravel()
   times=t[:,None]+delay*np.arange(2)
   q=f(times);q[:,:,:2]-=p[-1,:2];vel=u(times)
   for tail in [0,1,2,4]:
    if tail:
     term=(p[-1]-p[-1-tail])/tail
     d=term[:2]*p[-1,2]/(-term[-1])
    else:d=np.zeros(2)
    q2=q.copy();q2[...,:2]-=d
    worst=np.full_like(t,-1000)
    for ep in ['hermite','linear']:
     b,a=exact(*P,rotate(q2,angle[:,None]),rotate(vel,angle[:,None]),ep)
     score=np.maximum(freq(a,a,True),25*(abs(margins(b)).max((-1,-2))-1))
     worst=np.maximum(score,worst)
    i=worst.argmin()
    for ep in ['hermite','linear']:
     bt,hz,dt,rr=evaluate(v,t[i],angle[i],1,ep,'s'+str(w),tail)
     best.append(dict(w=w,amp=amp,tail=tail,ep=ep,dist=rr,dt=dt,t=t[i],theta=angle[i],b0=bt[0],b1=bt[1],f0=hz[0],f1=hz[1],margin=freq(hz,hz,True),z=abs(margins(bt)).max(),n=(worst<=0).sum()))
    print(w,amp,tail,round(worst[i],5),round(t[i],6),angle[i],sum(worst<=0))
 save('paired',best)
def nulls():
 # Monte Carlo at selected witness with paired rounded altitude samples
 rng=np.random.default_rng(343251);p=dict(data())[4]
 n=4096
 for w in (1,2,4):
  for amp in [0.,.4,.49]:
   selected=next(q for q in read('paired')if int(q['w'])==w and float(q['amp'])==amp and int(q['tail'])==1)
   t=float(selected['t']);ang=float(selected['theta'])
   times=t+delay*np.arange(2);lower=np.floor(times-w/2).astype(int);upper=lower+w
   c=times-w/2-lower
   p0=variation(p,w,t,amp);f,u,*_=curve(p0,'s'+str(w))
   q=f(times);q[:,:2]-=p[-1,:2]
   term=p[-1]-p[-2]
   q[:,:2]-=term[:2]*p[-1,2]/(-term[-1])
   v=u(times)
   x=np.broadcast_to(q,(n,2,3)).copy();v0=np.broadcast_to(v,(n,2,3)).copy()
   random=p[406:422,2][None,:]+rng.uniform(-.5,.5,(n,16))*.3048
   lo=lower-406;hi=upper-406
   velocities=((random[:,hi]-random[:,lo])*(1-c)+(random[:,hi+1]-random[:,lo+1])*c)/w
   index=np.floor(times).astype(int)-406;frac=times%1
   x[:,:,2]=random[:,index]*(1-frac)+random[:,index+1]*frac
   v0[:,:,2]=velocities
   z=[]
   for ep in ['linear','hermite']:
    B,H=exact(*P,rotate(x,ang),rotate(v0,ang),ep)
    positive=(freq(H,H,True)<=0)&(abs(margins(B)).max((1,2))<=1)
    assert not (freq(H[:,::-1],H[:,::-1],True)<=0).any()
    z.append(positive)
   print('4096 random',w,amp,'linear',sum(z[0]),'hermite',sum(z[1]),'both',sum(z[0]&z[1]))
if __name__=='__main__':run();nulls()
