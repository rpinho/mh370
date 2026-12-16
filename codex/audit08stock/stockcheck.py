from stocktotals import *
def cross(x):
 p=getpath(x,.5)
 a=indices(p,link);b=indices(p,anchor)
 ts=p['ts']
 v=np.stack([p['ve'],p['vn'],p['vz']])
 air=v-np.array([p['u'],p['v'],ts*0])
 tangent=air/p['tas']
 force=np.gradient(v,ts,axis=1);force[2]+=G0
 norm=np.linalg.norm(np.cross(tangent.T,force.T),axis=1)
 along=np.sum(tangent*force,axis=0)
 q=p['qS']
 B0=DEFAULT_B777
 m=p['m'];sfc=B0.sfc_ref_kg_ns*B0.age_factor*(1+B0.sfc_mach_slope*(m-.84))*np.sqrt(p['T']/B0.t_ref_k)
 # independent forward integration, starting from the previously computed required TOT at 18:28
 y=B0.zfw_kg+F-x['polar500']
 def deriv(i,mass):
  from b777_fuel import drag_polar
  d=drag_polar(mass*norm[i]/q[i],m[i])[0]
  return -sfc[i]*(q[i]*d+mass*along[i])
 for i in range(a,b):
  dt=ts[i+1]-ts[i];k=deriv(i,y)
  y+=.5*dt*(k+deriv(i+1,y+k*dt))
 return y-B0.zfw_kg-500
def check():
 data={'center':load('fresh'),'bridge':load('bridge')};out=[]
 for x in load('stock'):
  if not x['final4']:continue
  j=int(x['id']);z=data[x['mode']][j]
  f=calc(z,.5)
  w=cross(x|z)
  out.append(dict(mode=x['mode'],id=j,forward_error=w,**{k:f[k]-x[k] for k in cols}))
 for k in ['forward_error']+cols:print(k,max(abs(x[k])for x in out))
 assert len(out)==85
 wr('fuel_checks',out)
if __name__=='__main__':check()
