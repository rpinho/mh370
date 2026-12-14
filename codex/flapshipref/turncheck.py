from stress import *
def run():
 axes,g=model();a,q,o,f,r,v=ship();p=predict(axes,g,q)['primary']
 ok=np.isfinite(p).all(axis=1);z=ok&(a['local']==1);u=ok&~z
 t=q[:,0]*1440;T1=day('2014-12-03T09:30Z')*1440;T2=day('2014-12-03T09:42Z')*1440
 # Independent centered GPS course estimate using ±4/6 minute differences interpolated in time; no gaps bridged at turns.
 data=np.genfromtxt(source,delimiter=',',names=True,dtype=None,encoding='utf8');raw_t=np.array([day(x)for x in data['time']])*1440
 G=Geod(ellps='WGS84')
 def velocity(span):
  t1=np.maximum(t-span,raw_t[0]);t2=np.minimum(t+span,raw_t[-1])
  def coord(tx):return [np.interp(tx,raw_t,data[f])for f in ['longitude','latitude']]
  az,_,d=G.inv(*coord(t1),*coord(t2));return np.c_[np.sin(np.deg2rad(az)),np.cos(np.deg2rad(az))]*(d/(60*(t2-t1)))[:,None]
 with open('jump.csv','w')as fp:
  w=csv.writer(fp,lineterminator='\n');w.writerow(['gps_half_window_min','turn_window_min','scale','angle_deg','obs_residual_jump','pred_residual_jump','discrepancy','required_true_minus_model_jump','inferred_scale_uniform_error','inferred_angle_uniform_error'])
  for span in [1,2,4,6]:
   X=velocity(span)-p
   err=o-p;K=1-complex(*coeff(X[u],err[u]))
   for length in [10,15,20,25,30]:
    before=z&(t<T1)&(t>=T1-length);after=z&(t>=T2)&(t<T2+length)
    def jump(x):return mean(x[after])-mean(x[before])
    a0=jump(err);x0=jump(X);pred=transfer(x0[None],coeff(X[u],err[u]))[0]
    kd=1-complex(*coeff(x0[None],a0[None]))
    miss=norm(pred-a0)
    w.writerow([span,length,*np.round([abs(K),np.rad2deg(np.angle(K)),norm(a0),norm(pred),miss,miss/abs(K),abs(kd),np.rad2deg(np.angle(kd))],6)])
    assert norm(a0)<.06 and miss/abs(K)>.09
 # Inject known clockwise bias on arbitrary ship-water differences. Signed component recovery checked independently.
 rng=np.random.default_rng(3652)
 n=8192
 theta=rng.uniform(-.08,.08,n);scale=rng.uniform(.95,1.05,n)
 v=rng.normal(size=(n,2));w=rng.normal(size=(n,2));S=v*4
 E=w-S
 obs=S+np.column_stack([E[:,0]*np.cos(theta)+E[:,1]*np.sin(theta),E[:,1]*np.cos(theta)-E[:,0]*np.sin(theta)])*scale[:,None]
 co=np.array([1-complex(*coeff(x[None],e[None]))for x,e in zip(S-w,obs-w)])
 assert np.max(np.abs(abs(co)-scale))<1e-12 and np.max(abs(np.angle(co)-theta))<1e-12
 recovered=obs-np.array([transfer(x[None],[k.real,k.imag])[0]for x,k in zip(S-obs,1/co-1)])
 assert np.max(norm(recovered-w))<1e-12
 print('Recovered injected rotation/gain, n',n,'max error',np.max(norm(recovered-w)))
if __name__=='__main__':run()
