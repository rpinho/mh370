from imagery import *
from scipy.interpolate import interp1d, RegularGridInterpolator
def avg(t,v):
 times=np.arange(-24,408,24)
 assert t[0]<=times[0]and t[-1]>=times[-1]+24
 fn=interp1d(t,v,axis=0)
 u=[]
 for t0 in times:
  q=np.r_[t0,t[(t>t0)&(t<t0+24)],t0+24]
  u.append(np.trapezoid(fn(q),q,axis=0)/24)
 return times+12,np.array(u)
def calc(label,F):
 H.c=F
 a=H.run(p[:1],np.array([.012]),dt=.5)[0]
 error=dist(a,H.coords[target]);close=dist(a,co).min()
 return dict(label=label,lon=round(a[0],7),lat=round(a[1],7),miss=round(float(error),5),nearest_grade5=round(float(close),5))
def run():
 z=np.load('depth.npz');u=z['uv'].transpose(2,1,3,4,0)/1000.;t=z['t'];x=z['x'];y=z['y']
 assert t[0]==-24 and t[-1]==408 and max(np.diff(t))<=6
 times,e=avg(t,3*t+9);assert max(abs(e-(3*times+9)))<1e-10
 rows=[];B=model(4)
 rows.append(calc('full_surface',old))
 for k,a in [('0',u[0]),('2',u[1]),('2.5',u[1]*.75+u[2]*.25),('4',u[2])]:
  fn=RegularGridInterpolator((t,y,x),a)
  rows.append(calc(k+'_instant',fn))
  if k=='0':assert rows[-1]['miss']==rows[0]['miss']
  b,d=avg(t,a);fn=RegularGridInterpolator((b,y,x),d)
  rows.append(calc(k+'_daily',fn))
  if k=='2.5':
   gx,gy=B.grid[2],B.grid[1]
   gx=gx[(gx>=x[0])&(gx<=x[-1])];gy=gy[(gy>=y[0])&(gy<=y[-1])]
   q=np.stack(np.meshgrid(b,gy,gx,indexing='ij'),axis=-1)
   sample=fn(q)
   rows.append(calc(k+'_daily_resampled',RegularGridInterpolator((b,gy,gx),sample)))
   ref=B(q);assert ref.shape==sample.shape
   vel=(sample-ref)
   for key,r in [('route',((q[...,2]>=91)&(q[...,2]<=93)&(q[...,1]>=-36)&(q[...,1]<=-34))),('origin',((abs(q[...,2]-p[0,0])<.12)&(abs(q[...,1]-p[0,1])<.12)))]:
    z0=vel[r]
    print(key,len(z0),'component mean m/s',z0.mean(0),'rms',np.sqrt(np.mean(np.sum(z0*z0,axis=1))))
 rows.append(calc('BRAN',B));output('depthcheck',rows)
if __name__=='__main__':run()
