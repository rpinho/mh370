from radio import *
from tests import independent
from scipy.optimize import brentq
def profile(h):
 rows=np.loadtxt('pullout.csv',delimiter=',',skiprows=1)
 for a,b in zip(rows,rows[1:]):
  if not a[3]>=h>=b[3]:continue
  d=b[0]-a[0]
  def pos(t):return a[1:4]+a[4:7]*t+a[7:]*t*t/2+(b[7:]-a[7:])*t**3/(6*d)
  assert norm(pos(d)-b[1:4])<1e-6
  if h==0:return b[1:3]
  return pos(brentq(lambda t:pos(t)[2]-h,0,d))[:2]
def shifted(ep,h,clock):
 k,m,T,V,Q=cells(ep);ref=float(read('clock')[3]['reference_s'])
 q=Q.copy();q[...,:2]-=profile(h)
 return subset([k,m,T,V,q],(k==4)&(T[:,0]<=ref+clock)&(T[:,2]>=ref-clock))
def control():
 rng=np.random.default_rng(31705)
 for h in [0,10]:
  for ep in ['linear','hermite']:
   b=shifted(ep,h,90);n=4096;passed=0;rev=0
   for i in range(n//64):
    q=subset(b,rng.integers(0,len(b[0]),64))
    k,m,T,V,Q=q;x,y=94.,-34.
    L,U,F,G=score((x,y),ep,q,120,0,5,0,1,True)
    j=rng.integers(0,144,64);angle=5*j+rng.uniform(-2.5,2.5,len(j));sgn=np.where(j<72,1,-1)
    u,w,_=g.fwd(*np.broadcast_arrays(x,y,rng.uniform(0,360,len(j)),rng.uniform(0,120,len(j))))
    t=rng.uniform(0,1,(len(j),1,1))
    q0=Q[:,:,0]*(1-t)**3+3*Q[:,:,1]*t*(1-t)**2+3*Q[:,:,2]*t*t*(1-t)+Q[:,:,3]*t**3
    v0=V[:,:,0]*(1-t)**2+2*V[:,:,1]*t*(1-t)+V[:,:,2]*t*t
    f=[]
    for z in (0,1):
     r=rotate(q0[:,z],angle,sgn)
     a,c,_=g.fwd(u,w,np.degrees(np.arctan2(*r[:,:2].T)),norm(r[:,:2]))
     B,H=independent(a,c,r[:,2],rotate(v0[:,z],angle,sgn),z,ep)
     low,top,lf,tf=[e[np.arange(len(j)),j,z] for e in (L,U,F,G)]
     assert ((low<=B)&(B<=top)&(lf<=H)&(H<=tf)).all()
     rev+=sum((H[::-1]<lf)|(H[::-1]>tf))
    passed+=len(j)
   print(h,ep,passed,rev,flush=True)
   assert passed==4096 and rev>6000
def run():
 out=[]
 for ep in ['linear','hermite']:
  for h in [0,10]:
   for clock in (60,90):
    b=shifted(ep,h,clock)
    for n,x,y in rows():
     if clock==90 and n not in [671,674,1357]:continue
     for width in ([1,2] if n in [671,674,1357] else [1]):
      sub=b
      for step in [10,5,2,1,.5,.25]:
       if not len(sub[0]):break
       def grid(q):
        L,U,F,G=score((x,y),ep,q,120,0,step,0,1,True)
        return (np.maximum(np.maximum(margins(L),-margins(U)).max((-1,-2))-width,freq(F,G))<=1e-7).any(1)
       keep=np.concatenate([grid(subset(sub,slice(i,i+20)))for i in range(0,len(sub[0]),20)])
       sub=subset(sub,keep)
       if step==.25 or keep.sum()>200:break
       sub=split(sub)
      out.append(dict(id=n,ep=ep,contact=h,clock=clock,width=width,left=len(sub[0]),step=step,methods=' '.join(np.unique(sub[1])),first=sub[2].min(initial=np.inf)))
    print(ep,h,clock,[(r['id'],r['width'],r['left']) for r in out if r['left'] and r['ep']==ep and r['contact']==h and r['clock']==clock],flush=True)
 save('pullout_test',out)
if __name__=='__main__':control();run()
