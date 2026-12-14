from difference import *
rng=np.random.default_rng(290847)
tests=0
for n,x,y in rows():
 if n not in (671,674,1357):continue
 for ep in ['hermite','linear']:
  for case in [4,10]:
   p=dict(data())[case];ref=float(read('clock')[case-1]['reference_s'])
   for res in screen(x,y,ep,case):
    m=res['method'];pad=res['pad'];f,v,*_=curve(p,m)
    t=rng.uniform(ref-60,ref+60,4096)
    angle=rng.uniform(0,360,len(t));sign=rng.choice([-1,1],len(t));xx,yy,_=g.fwd(*np.broadcast_arrays(x,y,rng.uniform(0,360,len(t)),rng.uniform(0,10120,len(t))))
    freqs=[];width=float(m[1:])if m[0]=='s'else np.inf
    for j in (0,1):
     tj=t+j*delay;q=f(tj);q[:,:2]-=p[-1,:2]
     q=rotate(q,angle,sign);a,b,_=g.fwd(xx,yy,np.degrees(np.arctan2(*q[:,:2].T)),norm(q[:,:2]))
     w=rotate(v(tj)+rng.uniform(-1,1,q.shape)*[4,4,.3048]*pad/width,angle+pad*rng.uniform(-.5,.5,len(t)),sign)
     B,F=independent(a,b,q[:,2],w,j,ep)
     _,u,h=terms(a,b,q[:,2],j,ep)
     assert abs(u+inner(h,w)-F).max()<1e-6
     freqs.append(F)
    assert np.max(freqs[0]-freqs[1])<=res['bound']
    assert np.min(freqs[0]-freqs[1]+res['bound']+500)>res['bound']
    tests+=len(t)
print(tests,'random common-displacement cases passed Cartesian and upper-bound checks')
