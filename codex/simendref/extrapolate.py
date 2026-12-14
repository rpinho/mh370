from core import *
def horizon(h,s,u,w,a,b):
 v=s-a*.5-.3048
 y=h+.1524
 if v<=0 or v*v<=2*y*a:return v,-1,-1
 t=2*y/(v+np.sqrt(v*v-2*a*y))
 return v,t,t*(u+4*np.sqrt(2)+b/2+b*t/2)
def run():
 rng=np.random.default_rng(618);n=4096
 h=rng.uniform(50,300,n);s=rng.uniform(75,200,n)
 u=rng.uniform(15,300,n);a=rng.uniform(.1,8,n);b=rng.uniform(.1,25,n)
 bench=np.array([horizon(*q)for q in zip(h,s,u,np.zeros(n),a,b)])
 assert np.min(bench[:,1])>0
 z=h+.1524-bench[:,1]*(s-a*.5-.3048)+a*bench[:,1]**2/2
 assert np.max(abs(z))<1.e-5
 assert np.sum(abs(h+.1524-bench[:,1][::-1]*(s-a*.5-.3048)+a*bench[:,1][::-1]**2/2)>1)>3900
 print('4096 worst-case bounds and shifted negatives')
 out=[]
 for k,p in data():
  h=p[-1,2];v=p[-1]-p[-2];s=-v[2];u=norm(v[:2]);d=np.diff(p,n=2,axis=0)
  top=d[:,2].max();hor=norm(d[:,:2]).max()
  threshold=2*s-0.6096+4*(h+.1524)-np.sqrt((2*s-.6096+4*(h+.1524))**2-4*(s-.3048)**2)if s>.3048 else -1
  for shift in [0,500]:
   for spec in ['empirical','1.25x','1.5x','5','8','9','10','12','15','20']:
    x={'empirical':1,'1.25x':1.25,'1.5x':1.5}.get(spec)
    a=top*x if x else float(spec);b=hor*x if x else float(spec)
    sink,t,r=horizon(h+shift,s,u,0,a,b)
    out.append(dict(case=k,h=h,shift=shift,model=spec,zcap=a,hcap=b,minimumsink=sink,seconds=t,range_m=r,threshold_nominal=threshold))
  print(k,'nominal acceleration threshold',round(threshold,2),'worst travel empirical,1.25x,1.5x,5,8,9,10,12,15,20',np.round([r['range_m']for r in out if r['case']==k and r['shift']==0],1))
 save('extrapolated',out)
if __name__=='__main__':run()
