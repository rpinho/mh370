from light import *
def end(t,kt,az,b,smooth,h,n):
 a=np.linspace(0,1,n+1)
 s=(a[:-1]+a[1:])/2
 if smooth:s=s*s*(3-2*s)
 speed=kt*K
 theta=(296+(az[:,None]-296)*s)*rad
 tr=dt*speed[:,None]/n
 east=tr*np.sin(theta);north=tr*np.cos(theta)
 be=(b-start)*speed;af=(t-b-dt)*speed
 e=np.column_stack((be*np.sin(296*rad),east,af*np.sin(az*rad)))
 u=np.column_stack((be*np.cos(296*rad),north,af*np.cos(az*rad)))
 y=y0*rad+np.cumsum(u,axis=1)/6371000
 E=1-(1-1/298.257223563)**2
 for _ in range(4):
  m=y.copy();m[:,1:]=(y[:,1:]+y[:,:-1])*.5;m[:,0]=(y[:,0]+y0*rad)*.5
  N=6378137/np.sqrt(1-E*np.sin(m)**2)
  y=y0*rad+np.cumsum(u/(N**3/6378137**2*(1-E)+h),axis=1)
 x=x0*rad+(e/np.cos(m)/(N+h)).sum(1)
 return np.stack((x/rad,y[:,-1]/rad),axis=-1)
def solve(k,points,s,h,n):
 b=np.full_like(k,turn);a=np.full_like(k,185.)
 for _ in range(7):
  y=end(light,k,a,b,s,h,n);z=points-y
  A=(end(light,k,a+.001,b,s,h,n)-y)*1000
  B=(end(light,k,a,b+.01,s,h,n)-y)*100
  update=np.linalg.solve(np.stack((A,B),axis=-1),z[:,:,None])[:,:,0]
  a+=update[:,0];b+=update[:,1]
 assert abs(points-end(light,k,a,b,s,h,n)).max()<1.e-8
 return a,b
def lab():
 rng=np.random.default_rng(1994)
 for s in [0,1]:
  k=rng.uniform(390,540,2048);a=rng.uniform(165,203,2048);b=rng.uniform(-1470,-1320,2048)
  p=end(light,k,a,b,s,11582.4,16);az,t=solve(k,p,s,11582.4,16)
  assert max(abs(az-a))<.0001 and max(abs(t-b))<.0001
  assert sum(abs(az-a[rng.permutation(len(a))])<1.e-4)<10
 print('4096 inverse trajectory injections passed',flush=True)
def run():
 lab()
 import light as l
 initial=l.fit
 rows=[i for i in csv.DictReader(open('routes.csv'))if i['constant']==i['smooth']=='0']
 out=[];keepers=[]
 for j,r in enumerate(rows):
  site=float(r['lon']),float(r['lat']);h=float(r['alt'])
  for s in [0,1]:
   k=np.arange(390.,541.);a,b=solve(k,np.tile(site,(len(k),1)),s,h,128)
   # Fast proxy for preselection, followed by independent integration of all plausible fits.
   x,y=g.fwd(np.full_like(k,site[0]),np.full_like(k,site[1]),a,(hours[0]-light)*k*K/(1+h/6371000))[:2]
   proxy=timing(np.full_like(k,hours[0]),x,y,np.full_like(k,h))-11500.
   trial=[]
   for u,v,w,approx in zip(k,a,b,proxy):
    p=(u,u,v,w,s)
    x,y=walk([light,hours[0]],p,h)
    err=timing(hours[0],x[1],y[1],h)-11500.
    if abs(err)>31:continue
    l.fit=lambda *args:(p,0.)
    z=test(r['tag'],site,h,1,s)
    assert abs(z['t1941']-err)<.1 and z['gap_m']<50
    assert start<w<light-dt
    z['solver']=''
    trial.append(z)
    keepers.append(z)
   good=[q for q in trial if q['passes']]
   ks=[int(q['out_kts'])for q in good]
   out.append(dict(tag=r['tag'],smooth=s,rechecked=len(trial),passes=len(ks),knots=' '.join(map(str,ks)),late=sum(max(abs(q[hr])for hr in ('t2041','t2141','t2241'))<=29 for q in good)))
   print(out[-1],flush=True)
  l.fit=initial
 emit('grid',out);emit('border',keepers)
if __name__=='__main__':run()
