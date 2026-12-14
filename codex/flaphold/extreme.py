from flow import *
from drift import load as otherload,stokes,integrate as other
def check():
 a=otherload('ocean.npz');w,_=stokes();grids=load()
 starts=[z for z in read('starts.csv')if z['group']=='new'and z['first']=='1']
 gen=np.random.default_rng(54851)
 out=[]
 for date in DAYS:
  rows=[z for z in starts if z['day']==str(date)]
  noise=gen.uniform(-.0005,.0005,(len(rows),257,2))
  gen.uniform(-.0005,.0005,(len(rows),257,2));noise[:,0]=0
  for i,z in enumerate(rows):
   if z['id']not in ('101807','101727'):continue
   m=2 if z['id']=='101807' else 0
   p=np.array([float(z['x']),float(z['y'])])+noise[i]
   for h in [.25,.125,.0625]:
    t=(date-epoch).days
    vi=integrate(grids,t,np.full(len(p),m),p,h=h)
    q=other(a,p,90,start=t,h=h,weight=int(m==2),wave=w)
    a0=vi[90][0];checkg=G.inv(*a0.T,*q[:,:2].T)[2]
    assert max(checkg)<1 and np.all(vi[90][1]==q[:,3])
    def spread(y):
     return G.inv(*y.T,np.full(len(y),y[0,0]),np.full(len(y),y[0,1]))[2]
    for d,(xy,status)in vi.items():
     s=spread(xy);u=s[(status==0)&(np.arange(len(s))>0)]
     if status[0]:continue
     out.append(dict(ID=z['id'],model=m,h=h,days=d,n=len(u),start_max_m=max(spread(p)),median_km=np.median(u)*.001,p95_km=np.quantile(u,.95)*.001,max_km=max(u)*.001,C_max_m=max(checkg)))
 save('extreme.csv',out)
if __name__=='__main__':check()
