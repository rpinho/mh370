import sys,os
from pathlib import Path
from contextlib import chdir
import numpy as np
root=Path(os.environ['MH_ROOT']).resolve()
sys.path.insert(0,str(root/'fuelwidth'))
import budget as b
from budget import e,s,f,air
from concurrent.futures import ProcessPoolExecutor
def series(a,c,step):
 return np.linspace(a,c,int(np.ceil((c-a)/step))+1)
def path(r,z,step,mode):
 p=[float(r[k])for k in ['turn','c0','c1','k0','k1','bend']]
 t=np.r_[series(e.start,f.drop,step)[:-1],series(f.drop,e.finish,step)]
 def state(t):
  a,k,h=e.profile(t,z,p)
  return k*e.K*np.sin(a*e.D),k*e.K*np.cos(a*e.D),h
 east,north,h=state(t)
 ue,un,H=state((t[1:]+t[:-1])/2)
 x,y=e.move(e.x0,e.y0,ue*np.diff(t),un*np.diff(t),H)
 x=np.r_[e.x0,x];y=np.r_[e.y0,y]
 closure=np.linalg.norm(e.delta(x[-1],y[-1],z))
 assert closure<max(1.,step**2*.15)
 q=series(e.finish,f.end,step)
 hh=np.full_like(q,h[-1])
 speed=np.tile([[east[-1]],[north[-1]]],(1,len(q)))
 with chdir(root/'routeweather'):
  for i in range(6):
   dis=(speed[:,1:]+speed[:,:-1])*np.diff(q)*.5
   xp,yp=e.move(x[-1],y[-1],dis[0],dis[1],hh[:-1])
   xx=np.r_[x[-1],xp];yy=np.r_[y[-1],yp]
   if mode=='ground':break
   w=air.weather(r['wind'],q,xx,yy,hh)[1:3]
   new=speed[:,0,None]+w-w[:,0,None]
   err=np.max(abs(new-speed));speed=new
   if err<1.e-8:break
  assert mode=='ground' or err<1.e-8
  assert abs(speed[0,0]-east[-1])+abs(speed[1,0]-north[-1])<1.e-9
  t=np.r_[t,q[1:]];east=np.r_[east,speed[0,1:]];north=np.r_[north,speed[1,1:]];h=np.r_[h,hh[1:]]
  T,u,w,P=air.weather(r['wind'],t,np.r_[x,xp],np.r_[y,yp],h)
 dv=lambda x: np.gradient(x,t,edge_order=2)
 vertical=dv(h)
 A=np.array([dv(east),dv(north),e.G+dv(vertical)])/e.G
 rel=np.array([east-u,north-w,vertical])
 V=np.linalg.norm(rel,axis=0)
 tan=(A*rel).sum(axis=0)/V
 n2=(A*A).sum(axis=0)-tan*tan
 assert min(n2)>.5 and max(n2)<2
 return (t,h,P,T,V,tan,n2,.5*V*V*P*100*427.8/(f.R*T)),closure
def one(task):
 r,z,mode,step,a=task
 model,miss=path(r,z,step,mode)
 t,h,P,T,V,tan,n2,qS=model
 diag=f.evalpath(model);q=b.piece(model)
 mach=V/np.sqrt(1.4*f.R*T)
 smooth=s.trajectory(a,model)
 return dict(km=r['site'],wind=r['wind'],family=r['family'],mode=mode,step=step,join_m=miss,local=q,smooth=smooth,local_margin=f.F-q,smooth_margin=f.F-smooth,climb=diag['climb_extra_kg'],flow_pct=diag['flow_shift_pct'],peakKCAS=air.kcas(mach,P).max(),peakMach=mach.max(),min_force=diag['min_relative_force'],outside_min=diag['extrap_min'])
def run():
 b.controls();a=s.fit(f.table)
 states={(z['site'],z['cal']):{k:float(z[k])for k in ['x','y','hdg','kt','h']}for z in e.read(root/'longwidth/states.csv')}
 rr=[dict(r,wind=r['cal'],family='prior')for r in e.read(root/'uniformfit/results.csv')if r['mode']=='timings']
 rr+=[dict(r,family='light')for r in e.read(root/'lightbend/epochs.csv')if int(r['bend'])==9000]
 args=[(r,states[r['site'],r['wind']],mode,step,a)for r in rr if r['wind']!='ERA5'for mode,step in [('air',10.),('ground',2.),('air',2.)]]
 assert len(args)==204
 with ProcessPoolExecutor(4)as pool:out=list(pool.map(one,args))
 e.write('totals',out)
 for family in ['prior','light']:
  q=[r for r in out if r['family']==family and r['mode']=='air' and r['step']==2.]
  for k in ['local_margin','smooth_margin','peakKCAS','peakMach','climb','flow_pct','outside_min','min_force','join_m']:
   print(family,k,min(r[k]for r in q),max(r[k]for r in q))
if __name__=='__main__':run()
