from flight import *
def switch(x,y,leader):
 m=x-y
 dx=x[leader]-x
 dm=m[leader]-m
 # f(c)=x-c*m, original leader at c=1. Need f_lead>=f_j.
 assert leader==y.argmax()
 denom=np.where(dm<0,dm,-1)
 lb=np.where(dm<0,dx/denom,-np.inf)
 i=lb.argmax()
 return max(0.,lb[i]),i
def controls():
 rng=np.random.default_rng(65)
 for _ in range(4096):
  x=rng.uniform(.01,1,120);m=x*rng.random(120)
  y=x-m;lead=y.argmax()
  c,i=switch(x,y,lead)
  assert c<1
  assert np.argmax(x-(c+1e-10)*m)==lead
  if c>0:assert np.argmax(x-(c-1e-10)*m)!=lead
def test():
 controls()
 results=[]
 for label in ['45_75','45_90']:
  f=np.load(label+'.npy')
  pre=G.score(G.A,f)[0]
  for k in ('all','historical','recent'):
   if k=='all':base=pre;mass=pre*(1-G.pod)
   else:
    old=G.grid['pod_atsb_oi18'].astype(float)
    assert np.max(old-G.pod)<1e-5
    if k=='recent':base=pre*(1-old)
    else:
     base=pre*(1-G.grid['pod_oi2526'].astype(float))
    mass=pre*(1-G.pod)
    assert np.min(base-mass)>-1e-6
   x=G.blocks(base).ravel();y=G.blocks(mass).ravel()
   lead=y.argmax()
   c,i=switch(x,y,lead)
   if c>0:
    assert np.argmax(x-c*(x-y)+1e-9*(x-y))!=lead
    assert np.argmax(x-c*(x-y)-1e-9*(x-y))==lead
   pos=lambda j:R.center(*np.unravel_index(j,(86,22)))
   a,b=pos(lead);aa,bb=pos(i)
   results.append([label,k,c,a,b,aa,bb,R.wgs.inv(b,a,bb,aa)[2]/1000,y[lead]/y.sum(),y[i]/y.sum()])
 R.save('switch','range component crossover lat lon rival_lat rival_lon delta_km top share_rival',results)
if __name__=='__main__':test()
