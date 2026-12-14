from stress import *
def run():
 a,q,o,f,r,v=ship();axes,g=model();allp=predict(axes,g,q)
 l=a['local']==1;ok=np.isfinite(allp['primary']).all(axis=1);u=~l&ok;z=l&ok
 shipv=v[:,None]*f;t=q[:,0]*1440
 h=np.floor(24*q[:,0]).astype(int)
 # Formal shape O=S+K(T-S). Under T=P regress O-P on S-P and invert K on separate rows.
 # C is a 2D constant underlying error. Under local uniform C, algebraic transfer is exact.
 with open('transfer.csv','w')as fp:
  w=csv.writer(fp,lineterminator='\n')
  w.writerow(['test','K_angle','K_scale','corrected_E','corrected_N','corrected_RMS','pure_heading_E','pure_heading_N','combined_jump_E','combined_jump_N','observed_jump_E','observed_jump_N','separation_km','time_gap_min'])
  pre=z&(t>=day('2014-12-03T09:10Z')*1440)&(t<day('2014-12-03T09:30Z')*1440)
  post=z&(t>=day('2014-12-03T09:42Z')*1440)&(t<day('2014-12-03T10:02Z')*1440)
  def delta(x):return mean(x[post])-mean(x[pre])
  def corrected(k):return o-transfer(shipv-o,[np.real(1/k)-1,np.imag(1/k)])
  sep=Geod(ellps='WGS84').inv(*mean(q[pre])[3:1:-1],*mean(q[post])[3:1:-1])[2]/1000
  for method,p in allp.items():
   x=shipv-p;err=o-p
   ba=coeff(x[u],err[u]);k=1-complex(*ba)
   adj=corrected(k)-p;pure=corrected(k/abs(k))-p
   w.writerow([method,*np.round([np.rad2deg(np.angle(k)),abs(k),*mean(adj[z]),rms(adj[z]),*mean(pure[z]),*transfer(delta(x)[None],ba)[0],*delta(err),sep,delta(t)],6)])
 # Sensitivity: require correction able to account for both pre and post mean offsets.
 p=allp['primary'];x=shipv-p;e=o-p
 for tag,mask in [('all_local',z),('NE_only',z&(np.rad2deg(np.arctan2(*f.T))<65)),('20min',pre|post)]:
  X=x[mask];Y=e[mask]
  B=np.stack([X,right(X),np.tile([1,0],(len(X),1)),np.tile([0,1],(len(X),1))],axis=-1).reshape(-1,4)
  print(tag,'beta along cross+constant E,N',np.linalg.lstsq(B,Y.ravel(),rcond=None)[0],'cond',np.linalg.cond(B))
 # Bias-only residual needed at local turn unless water/model mismatch changes appreciably.
 obs=delta(e);pred=transfer(delta(x)[None],coeff(x[u],e[u]))[0]
 print('unexplained jump under fixed calibration',norm(obs-pred))
 # Each local origin time +/- hour. Drop uncertain first or final 30 minutes.
 for exclusion in [0,30,60,90]:
  ix=z&(t>=t[z].min()+exclusion)&(t<=t[z].max()-exclusion)
  print('trim',exclusion,sum(ix),mean(e[ix]))
if __name__=='__main__':run()
def required():
 from scipy.optimize import brentq
 a,q,o,f,r,v=ship();axes,g=model();p=predict(axes,g,q)['primary']
 s=v[:,None]*f;l=(a['local']==1)&np.isfinite(p).all(axis=1)
 X=mean((s-o)[l]);Y=mean((s-p)[l])
 def residual(theta=0,scale=1):
  k=1/(np.exp(1j*np.deg2rad(theta))*scale)
  return Y-X*k.real-np.array([X[1],-X[0]])*k.imag
 ang=brentq(lambda t:residual(t)[0],0,20);factor=X[0]/Y[0]
 exact=[np.rad2deg(np.arctan2(*X)-np.arctan2(*Y)),norm(X)/norm(Y)]
 assert norm(residual(*exact))<1e-10
 print('Pure clockwise rotation for zero E',ang,residual(ang))
 print('Pure gain for zero E',factor,residual(0,factor))
 print('Both mean components zero at',exact)
 print('Heading only 3 degrees',residual(3))
if __name__=='__main__':required()
