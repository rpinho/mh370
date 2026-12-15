import os,sys
import numpy as np
from pathlib import Path
root=Path(os.environ['MH_ROOT']).resolve()
sys.path[:0]=[str(root/p)for p in ('southfuel','pressureheight','pressureearly')]
import check as C
import local as A
import fit as E
from run import f,s,e,L,w
dates=[w.t1-i for i in (360,240,120,0)]

def mainleg(r,step):
 W=r['w'];mode=r['mode'];mach=r['kind']=='mach'
 x,y,lon,lat,speed=map(float,[r[k] for k in ('origin_x','origin_y','lon','lat','value')])
 az,_,d=w.g.inv(x,y,lon,lat)
 dist=np.linspace(0,d,1+int(np.ceil(80000/step)))
 X,Y,z=w.g.fwd(dist*0+x,dist*0+y,dist*0+az,dist,return_back_azimuth=False)
 u=(1-e.e2*np.sin(Y*e.D)**2)**(-.5)
 N=e.earth*u;M=e.earth*(1-e.e2)*u**3
 time=np.linspace(w.t0,w.t1,len(dist))
 for i in range(8):
  T,U,B,H=C.metp(W,time,X,Y,mode)
  sn=np.sin(z*e.D)*(1+H/N);cs=np.cos(z*e.D)*(1+H/M)
  hd=np.arctan2(sn,cs);k=np.hypot(sn,cs)
  V=w.inversion(U,B,hd,speed*(np.sqrt(1.4*f.R*T) if mach else f.K))
  new=w.t0+f.cumulative_trapezoid(k/V,dist,initial=0)
  err=abs(new-time).max();time=new
 assert err<1e-5 and abs(time[-1]-w.t1)<.08
 time=w.t0+(time-w.t0)*(w.t1-w.t0)/(time[-1]-w.t0)
 return time,X,Y,V*np.sin(hd),V*np.cos(hd)

def model(r,sm,step):
 W=r['w'];mode=r['mode'];p=E.fit(r,sm)
 grid=lambda a,b:np.linspace(a,b,1+int(np.ceil((b-a)/step)))
 tb=np.unique(np.r_[grid(L.start,p[3]),grid(p[3],p[3]+214),grid(p[3]+214,w.t0)])
 xb,yb=E.route(tb,p,W)
 v,hd=L.velocity(tb,p)
 time,X,Y,U,N=mainleg(r,step)
 gap=w.g.inv(xb[-1],yb[-1],X[0],Y[0])[2]
 dv=np.hypot(v[-1]*e.K*np.sin(hd[-1]*e.D)-U[0],v[-1]*e.K*np.cos(hd[-1]*e.D)-N[0])
 assert gap<1. and dv<.005,(gap,dv)
 t=np.unique(np.r_[tb,grid(w.t0,dates[0]),grid(dates[0],dates[-1]),dates])
 a=t[len(tb):];assert min(np.diff(t))>.1
 def join(b,q):return np.r_[b,np.interp(a,time,q)]
 XX=join(xb,X);YY=join(yb,Y)
 T,u,n,H=C.metp(W,t,XX,YY,mode)
 U=join(v*e.K*np.sin(hd*e.D),U)
 N=join(v*e.K*np.cos(hd*e.D),N)
 grad=lambda q:np.gradient(q,t,edge_order=2)
 up=grad(H)
 A=np.array([grad(U),grad(N),f.G+grad(up)])/f.G
 air=np.array([U-u,N-n,up])
 V=np.linalg.norm(air,axis=0)
 tan=(A*air).sum(axis=0)/V
 n2=(A*A).sum(axis=0)-tan**2
 Vref=float(r['value'])*(np.sqrt(1.4*f.R*T) if r['kind']=='mach' else f.K)
 err=max(abs(V-Vref)[t>=w.t0]);assert err<.005,err
 met=dict(gap=gap,dv=dv,verr=err,up=max(abs(up)),ktmin=min(V/f.K*np.sqrt(216.65/T)),ktmax=max(V/f.K*np.sqrt(216.65/T)))
 return (t,H,t*0+C.P,T,V,tan,n2,.5*C.P*100*427.8*V**2/(f.R*T)),met
if __name__=='__main__':
 A.b.controls();a=A.controls();w.controls()
 rows=[r for r in e.read(root/'pressureheight/results.csv') if r['mode']=='ray' and r['lat']=='-37.75' and r['n']=='960']
 assert len(rows)==4
 out=[]
 for r in rows:
  for sm in [0,1]:
   for step in [10,2]:
    data,met=model(r,sm,step)
    for endpoint in dates:
     p=tuple(z[data[0]<=endpoint] for z in data)
     assert p[0][-1]==endpoint
     margins={name:f.F-s.trajectory(a,p,factor=k)for name,k in [('smooth94',.94),('smooth97',.97),('smooth',1.),('smooth103',1.03)]}
     out.append(dict(case=r['w']+'_'+r['kind'],turn=sm,step=step,before=w.t1-endpoint,**met,**margins,**A.local(p)))
 e.write('cost',out)
 for k in list(out[0])[4:]:
  x=np.array([r[k] for r in out]).reshape(-1,2,4);err=abs(x[:,0]-x[:,1]).max();print(k,x[:,1,:].min(0),x[:,1,:].max(0),err);assert err<1
