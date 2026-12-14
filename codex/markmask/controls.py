from stress import *
def test():
 # Same speed active clocks. Direct witness check.
 for i,m in [(497,9),(562,3)]:
  start,end=witness(i,m,15)[2:4]; assert abs(end-start-1/3)<1e-6
  assert witness(i,m,15)[4]>8856
 for kind in ['mid','excess']:
  for err in [0,300]:
   for tag in ['first','second','either']:
    old=float('-inf')
    for m in (0,100,1000,5000,8000,9000,16000,20000):
     score=impact(15,1/3,m,tag,err,kind)
     assert score+1e-12>=old
     old=score
    assert old>0
 # Direct geometric lower bound on cost in each active interval, separately for every end and role
 # Recheck with exact shared duration and independent timing subdivision. Clamp both segment lengths.
 def verify(mm,err,i_only):
  z=coarse(15+2*err/1852,1/3)
  i,j,a,b=z.T;u=np.zeros(len(i),int);v=u.copy()
  for step in range(18):
   w=2**step
   def term(k,m,n,role):
    lo=n/w;hi=(n+1)/w
    d0=dist[k,m]-15*np.maximum(0,hi-1/3)-err/1852
    d1=dist[k+1,m]-15*(1-lo)-err/1852
    dm=C[k,m]-mm/1852-15*np.maximum.reduce([np.zeros_like(lo),.5-lo,hi-5/6])
    return np.maximum(np.maximum(d0,d1),0 if i_only==1-role else dm)
   d=term(i,a,u,0)+term(j,b,v,1)+T[a,b]
   valid=(d<=U*(np.minimum(65,j-i+(v-u+1)/w)-33)+1e-9)&((j-i)+(v-u-1)/w<=65)
   if not valid.any():return step
   assert valid.sum()<100000
   i,j,a,b,u,v=[np.repeat(x[valid],4)for x in [i,j,a,b,u,v]]
   u=2*u+np.tile([0,0,1,1],sum(valid));v=2*v+np.tile([0,1,0,1],sum(valid))
  raise Exception('negative not verified')
 for err,limits in [(0,(8480,8450,8850)),(300,(7980,7950,8750))]:
  for choice,m in enumerate(limits):
   print('excluded role 0 first,1 second,2 joint',choice,'r',m,'error m',err,'depth',verify(m,err,choice))
if __name__=='__main__':test()
