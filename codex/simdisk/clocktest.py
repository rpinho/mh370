from shapes import *
from tests import independent
def evaluate(p,t,angle,sign,ep,m,tailsec=0,shift=0):
 f,v,a,b=curve(p,m)
 assert a<=t<t+delay<=b
 q=f(t+np.arange(2)*delay);q[:,:2]-=p[-1,:2]
 vel=v(t+np.arange(2)*delay)
 if tailsec:
  term=(p[-1]-p[-1-tailsec])/tailsec
  duration=p[-1,2]/(-term[2])
  assert duration>0
  tail=term[:2]*duration;q[:,:2]-=tail
 else:duration=0;tail=np.zeros(2)
 h=rotate(q,angle,sign);u=rotate(vel,angle,sign)
 c,l=exact(*P,h[None],u[None],ep,shift)
 for i in range(2):
  dx,dy,alt=h[i]
  x,y,_=g.fwd(*P,np.degrees(np.arctan2(dx,dy)),np.hypot(dx,dy))
  b,f=independent(np.array([x]),np.array([y]),np.array([alt+shift]),u[i:i+1],i,ep)
  assert abs(c[0,i]-b[0])<1e-6 and abs(l[0,i]-f[0])<1e-6
 return c[0],l[0],duration,norm(tail)
def variation(p,w,t,slack):
 out=p.copy()
 for i,sign in enumerate([-1,1]):
  z=int(np.floor(t+i*delay-w/2))
  if w>1:
   for j in range(z,z+2):
    out[j,2]-=sign*.3048*slack
    out[j+w,2]+=sign*.3048*slack
  else:
   # t around 409.2 places greater interpolation weight on the second slope.
   assert t+i*delay-w/2-z>.5
   out[z:z+2,2]-=sign*.3048*slack
   out[z+2,2]+=sign*.3048*slack
 assert np.max(abs(out[:,2]-p[:,2]))<=.1524+1e-9
 return out
def examples():
 p=dict(data())[4]
 rows=[];witness=[]
 for t,a,s,w in [(411.5,285,-1,2),(409.2277465,21.7107656,1,4),(409.2328741,21.7792358,1,2)]:
  for rounding in [0,.4,.49]:
   v=variation(p,w,t,rounding)
   for ep in ['hermite','linear']:
    for tail in [0,1,2,4]:
     for delta in [-500,0,500]:
      b,f,dt,r=evaluate(v,t,a,s,ep,'s'+str(w),tail,delta)
      z=abs(margins(b)).max()
      for bias in [-10,0,10]:
       record=dict(t=t,w=w,az=a,sign=s,ep=ep,round_ft=rounding,tail=tail,dt=dt,r=r,delta=delta,bias=bias,b0=b[0],b1=b[1],z=z,f0=f[0]+bias,f1=f[1]+bias,weak=freq(f+bias,f+bias),ordinary=freq(f+bias,f+bias,True))
       rows.append(record)
       if delta==bias==0 and rounding in [0,.49]and ep=='hermite'and tail in [0,1]:
        print('examples',t,rounding,tail,np.round([dt,r,*b,z,*f,record['weak'],record['ordinary']],5))
 save('links',rows)
 assert any(q['ordinary']<0 and q['round_ft']>0 and q['tail']==0 and q['bias']==q['delta']==0 and q['z']<1 for q in rows)
 for rounding in [0,.4,.49]:
  for ep in ['linear','hermite']:
   a=[q for q in rows if q['ep']==ep and q['round_ft']==rounding and q['delta']==q['bias']==0]
   print('nominal, counts, weak, ordinary',ep,rounding,len(a),sum(q['weak']<=0 and q['z']<=1 for q in a),sum(q['ordinary']<=0 and q['z']<=1 for q in a))
def clocks():
 reference={int(float(q['case'])):float(q['reference_s'])for q in read('clock')}
 out=[]
 for ep in ['hermite','linear']:
  k,m,T,V,Q=cells(ep)
  for case in sorted(reference):
   z=k==case;b=reference[case]
   if not z.any():print('none',ep,case);continue
   t=T[z]
   dist=np.maximum(0,np.maximum(t[:,0]-b,b-t[:,2]))
   print('coarse',ep,case,round(b,3),'earliest/latest',t[:,0].min(),t[:,2].max(),'min gap',dist.min(),'hits ±10,30,60',*[sum(dist<=delta)for delta in [10,30,60]])
   for offset in [-500,0,500]:
    bm,ok=necessary(P,ep,tail=2000,shift=offset)
    for scale in [1,2]:
     near=(k==case)&ok&(bm.max(-1)<=scale)
     tt=T[near]
     d=np.maximum(0,np.maximum(tt[:,0]-b,b-tt[:,2]))
     out.append(dict(case=case,ep=ep,ref=b,offset=offset,scale=scale,n=len(d),distance=d.min()if len(d)else 9999,t0=tt[:,0].min()if len(d)else 9999,t1=tt[:,2].max()if len(d)else 9999))
 save('clocks',out)
 for scale in [1,2]:
  for o in [-500,0,500]:
   z=[q for q in out if q['scale']==scale and q['offset']==o]
   print(scale,o,'min reference slack',min(q['distance']for q in z),'remaining',sorted(set(q['case']for q in z if q['n'])))
if __name__=='__main__':examples();clocks()
