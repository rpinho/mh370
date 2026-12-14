import sys,os,numpy as np
from pathlib import Path
from contextlib import chdir
root=Path(os.environ['MH_ROOT']).resolve()
sys.path[:0]=[str(root/p)for p in ('fuelwidth','nearpoint','lightkin','lightwind')]
import budget as b,wind as w
from budget import s,f,e
with chdir(root/'lightkin'):import light as L,split
def path(r,step):
 W,kind=r['model'].split('_')
 p=tuple(float(r[k])for k in ('inbound','outbound','exit_track','begin','smooth'))
 h=w.h;grid=lambda a,b:np.linspace(a,b,1+int(np.ceil((b-a)/step)))
 tb=np.unique(np.r_[grid(L.start,p[3]),grid(p[3],p[3]+214),grid(p[3]+214,w.t0)])
 xb,yb=split.route(tb,p,h)
 assert w.g.inv(xb[-1],yb[-1],*w.light)[2]<.03
 v,hd=L.velocity(tb,p)
 x,az,d=w.line(-37.75)
 row=next(q for q in e.read(root/'lightwind/wind.csv')if q['lat']=='-37.75' and q['weather']==W and q['kind']==kind and q['n']=='960')
 speed=float(row['control'])
 dist=np.linspace(0.,d,1+int(np.ceil(20000/step)))
 X,Y,angle,k=w.location(dist,az)
 time=np.linspace(w.t0,w.t1,len(dist))
 for i in range(6):
  T,U,N,P=w.met(W,time,X,Y)
  V=w.inversion(U,N,angle,speed*(e.K if kind=='tas' else np.sqrt(1.4*f.R*T)))
  time=w.t0+f.cumulative_trapezoid(k/V,dist,initial=0)
 assert abs(time[-1]-w.t1)<.08 and abs(v[-1]*e.K-V[0])<.005
 t=np.r_[tb,grid(w.t0,f.end)[1:],grid(f.end,w.t1)[1:]]
 a=t[len(tb):]
 XX=np.r_[xb,np.interp(a,time,X)];YY=np.r_[yb,np.interp(a,time,Y)]
 T,U,N,P=w.met(W,t,XX,YY)
 u=np.r_[v*e.K*np.sin(hd*e.D),np.interp(a,time,V*np.sin(angle))]
 n=np.r_[v*e.K*np.cos(hd*e.D),np.interp(a,time,V*np.cos(angle))]
 du,dn=[np.gradient(q,t)/f.G for q in (u,n)]
 V=np.hypot(u-U,n-N)
 tan=((u-U)*du+(n-N)*dn)/V
 return t,t*0+h,P,T,V,tan,1+du**2+dn**2-tan**2,.5*P*100*427.8*V**2/(f.R*T)
def run():
 b.controls();fit=s.fit(f.table);out=[]
 for r in e.read(root/'lightcall/early.csv')[:8]:
  for step in (10,2):
   model=path(r,step)
   t,h,P,T,V,*_=model
   H=f.pressure_height(P)
   H=np.where(H>11000,11000-f.R*216.65/f.G*np.log(P/1013.25/(216.65/288.15)**(f.G/(.0065*f.R))),H)
   kt=V/e.K*np.sqrt(f.standard(H)/T)
   rate,outside=f.interp(H/30.48,kt)
   for endpoint in [f.end,w.t1]:
    p=tuple(q[t<=endpoint]for q in model)
    margins={name:f.F-s.trajectory(fit,p,factor=k)for name,k in [('low',.97),('base',1.),('high',1.03)]}
    out.append(dict(case=r['model'],smooth=r['smooth'],step=step,end=endpoint,loFL=min(H)/30.48,hiFL=max(H)/30.48,ktmin=min(kt),ktmax=max(kt),outside_min=np.trapezoid(outside,t)/60,**margins))
 e.write('scores',out)
 for k in list(out[0])[4:]:
  a=np.array([r[k]for r in out]).reshape(-1,2,2)
  print(k,a[:,1,:].min(0),a[:,1,:].max(0),abs(a[:,0]-a[:,1]).max())
if __name__=='__main__':run()
