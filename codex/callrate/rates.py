from trend import *
def motion(t,pt,rates,sec=.1):
 x,y,h,kt,hd=pt
 out=[]
 for rate in rates:
  xy=[]
  for q in t:
   edges=np.linspace(0.,q,max(2,int(abs(q)/sec+1)))
   a=hd+rate*(edges[:-1]+edges[1:])/2.
   d=np.diff(edges)*kt*e.K
   xx,yy=e.move(x,y,d*np.sin(e.D*a),d*np.cos(e.D*a),h)
   xy.append([xx[-1],yy[-1]])
  out.append(xy)
 return np.array(out)
def predict(ut,pt,rates,b,sec):
 t=ut-(ut[0]+ut[-1])/2;g=motion(t,pt,rates,sec);x,y=g[:,:,0].flatten(),g[:,:,1].flatten()
 p=np.tile(ut,len(rates));v=np.full_like(x,pt[3]);h=np.full_like(x,pt[2]);d=(pt[-1]+rates[:,None]*t).flatten()
 f=e.frequency(p,x,y,h,v,d,b)
 assert max(abs(f-c.alt(p,x,y,h,v,d,b)))<1.e-4
 k=e.frequency(p,x,y,h,v,d,b,1.)-f
 return f.reshape(len(rates),-1),k.reshape(len(rates),-1)
def tests():
 n=4096;rng=np.random.default_rng(15425)
 t=rng.uniform(100,3000,n);x=rng.uniform(90,98,n);y=rng.uniform(-30,9,n);h=np.full(n,10700.)
 u=rng.uniform(400,500,n);d=rng.uniform(160,210,n)
 f=e.frequency(t,x,y,h,u,d,9)
 pert=rng.uniform(-2,2,n)
 df=e.frequency(t,x,y,h,u,d,9,1.)-f
 fp=e.frequency(t,x,y,h,u,d,9,pert)
 assert max(abs((fp-f)/df-pert))<1e-8
 assert sum(abs((fp-f)/df-rng.permutation(pert))<1e-8)<12
 theta=rng.uniform(-.8,.8,n)
 g=e.frequency(t,x,y,h,u,d+theta,9)
 deriv=(e.frequency(t,x,y,h,u,d+.001,9)-e.frequency(t,x,y,h,u,d-.001,9))/.002
 second=(e.frequency(t,x,y,h,u,d+90.,9)+e.frequency(t,x,y,h,u,d-90.,9))/2-f
 fs=f+deriv*np.sin(theta*e.D)/e.D+second*(1-np.cos(theta*e.D))
 assert max(abs(fs-g))<1e-7 and sum(abs(fs-g[rng.permutation(n)])<1.e-7)<12
 tt=np.linspace(-25,25,6);Y=rng.uniform(-1,1,(n,1))*tt
 assert np.max(abs(coeff(tt,Y)-(Y[:,-1]-Y[:,0])/50))<1.e-8
 print('4096 heading and vertical controls passed')
def run():
 tests();t,y,h,l=load()
 z0=next(row for row in e.read(root/'longwidth/states.csv')if row['site']=='0'and row['cal']=='ERA5')
 z={k:float(z0[k])for k in ['x','y','h','kt','hdg']}
 f=next(q for q in e.read(root/'uniformfit/results.csv') if q['mode']=='timings'and q['cal']=='ERA5'and q['site']=='0')
 p=tuple(float(f[k])for k in ['turn','c0','c1','k0','k1','bend'])
 rates=np.arange(-20,21)/20;out=[]
 for j,w in enumerate([t<0,t>0]):
  q=w&(l=='Report');u=t[q];obs=y[q]
  mid=(u[0]+u[-1])/2;e.tt=np.r_[mid,e.finish]
  x,y0=e.Grid(.5).solve(z,p)
  assert np.linalg.norm(e.delta(x[-1],y0[-1],z))<.1
  hd,v,alt=e.profile(mid,z,p)
  pt=x[0],y0[0],alt,v,hd
  print(j,pt)
  b=[8,-33][j]
  f1,k=predict(u,pt,rates,b,.125);f2,k2=predict(u,pt,rates,b,.025)
  assert np.max(abs(f1-f2))<1.e-5
  for i,r in enumerate(rates):
   pred=f2[i];err=pred-obs
   shift=-float(err.max()+err.min())/2
   vz=(f2[20]-pred)/k2[i]/.00508
   out.append(dict(call=j,lat=pt[1],lon=pt[0],kt=v,heading=hd,rate=r,change_deg=r*np.ptp(u),level_slope=coeff(u,pred),net_hz=pred[-1]-pred[0],min_max_err=np.ptp(err)/2,best_shift=shift,nominal_max=max(abs(err)),sink_fpm_equivalent=max(abs(vz))))
  print('minmax',np.min([z['min_max_err']for z in out if z['call']==j]),np.max([z['min_max_err']for z in out if z['call']==j]))
 e.write('local',out)
if __name__=='__main__':run()
