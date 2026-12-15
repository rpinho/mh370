from force import *
from controls import controls
import csv
from radio import predict,gate,radio_test
def cum(s,step):return np.r_[s,s+np.cumsum(step)]
def directed(air,ac,delta):
 A=unit(air);b=mid(A);rel=np.linalg.norm(b,axis=1)
 vel=mid(np.linalg.norm(air,axis=1))[:,None]
 centripetal=vel*np.diff(A,axis=0)
 return (centripetal+ac)/delta[:,None],vel*b,rel
def trials():
 rng=np.random.default_rng(141);n=4096
 # Exactly constant descent speed from solved glide point, analytic constant density on each interval.
 h=rng.uniform(0,2900,n);v=rng.uniform(90,160,n)
 q=.5*rho(h)*v*v*S/(M*G)
 b=.047/q;c=.024*q+b
 sin=2*c/(np.sqrt(1+4*b*c)+1)
 air=v[:,None]*np.column_stack([np.sqrt(1-sin**2),np.zeros(n),-sin])
 T=balance(np.zeros_like(air),air,h)[0]
 assert abs(T).max()<1e-12
 for bad in [air[rng.permutation(n)],-air,air*rng.uniform(.85,1.2,n)[:,None]]:
  assert (abs(balance(np.zeros_like(air),bad,h)[0])<1e-8).sum()<10
 # Midpoint identity, independent of lift, wind and gravity
 air=rng.uniform(90,180,(n+1,1))*unit(rng.normal(size=(n+1,3)));t=rng.uniform(.02,1,n)
 w=rng.normal(size=(n,3));a,mom,r=directed(air,w,t)
 k=dot((np.diff(air,axis=0)+w)/t[:,None],unit(mom))
 assert abs(k-dot(a,unit(mom))-r*np.diff(np.linalg.norm(air,axis=1))/t).max()<1e-8
 print(n,'glide injections and independent midpoint identities passed')
def simulate(z,mode,span,start,verbose=False,blur=0.):
 tab=z['tab'];x1,y1,av,w1=path(z,mode,tab,blur);t,h=tab.T[:2]
 ks=np.unique(np.r_[np.arange(0,len(t),span),len(t)-1,*[np.argmin(abs(t-epoch))for epoch in [-120.,0.,8.027,25.027]]]);ks=ks[t[ks]>=start]
 t,H,x,y,air=[v[ks]for v in (t,h,x1,y1,av)]
 # Add 20 s of constant direction to estimate an actual sea crossing.
 n0=len(t)
 ts=np.arange(1,501,span)*.04
 t=np.r_[t,t[-1]+ts];H=np.r_[H,H[-1]+ts*air[-1,2]]
 air=np.vstack([air,np.tile(air[-1],(len(ts),1))]);x=np.r_[x,np.full(len(ts),x[-1])];y=np.r_[y,np.full(len(ts),y[-1])]
 H0=H.copy();A=unit(air);V=np.linalg.norm(air,axis=1);V0=V.copy()
 delta=np.diff(t);query=field(z,mode,blur)
 for run in range(100):
  W=query(t,x,y,H)
  a,mom,r=directed(air,np.diff(W,axis=0),delta)
  T,L,C,D,q=balance(a,mom,mid(H))
  V2=cum(V[0],-G*T*delta/r)
  err=abs(V2-V).max()
  if verbose:print(run,err)
  if err<1.e-9:break
  V=V2
  air=V[:,None]*A
  H=cum(H[0],delta*mid(air[:,2]))
  vel=air+W
  den=1-.0066943799901413165*np.sin(np.radians(y))**2
  RN=6378137/np.sqrt(den);RM=RN*(1-.0066943799901413165)/den
  u=vel[:,0]/((RN+H)*np.cos(np.radians(y)))
  v=vel[:,1]/(RM+H)
  x=cum(x[0],np.rad2deg(delta*mid(u)));y=cum(y[0],np.rad2deg(delta*mid(v)))
 else:raise ValueError('trajectory failed to converge')
 Tclosure=balance(np.diff(air+W,axis=0)/delta[:,None],mom,mid(H))[0]
 err=max(abs(Tclosure))
 assert err<1e-7,err
 j=np.where(H<=0)[0][0]
 assert j>0
 first=j-1
 f=H[first]/(H[first]-H[j])
 crossing=lambda a:a[first]+f*(a[j]-a[first])
 t_sea=crossing(t)-8.027
 lat=np.radians(y1[-1]);den=1-.0066943799901413165*np.sin(lat)**2
 dx=np.radians(6378137/np.sqrt(den)*np.cos(lat));dy=np.radians(6378137*(1-.0066943799901413165)/den**1.5)
 sea_m=np.hypot(dy*(crossing(y)-y1[-1]),dx*(crossing(x)-x1[-1]))
 # Recover the bank required to follow the selected direction through shear.
 direction=unit(mom[:j]);right=unit(np.cross(direction,[0,0,1]));up=np.cross(right,direction)
 total=a[:j]+[0,0,G]
 phi=np.degrees(np.arctan2(dot(total,right),dot(total,up)))
 sample=mid(t)[:j]
 rate=abs(np.diff(phi)/np.diff(sample))
 one=sample[sample+1<sample[-1]]
 smooth=abs(np.interp(one+1,sample,phi)-phi[:len(one)])
 temp=288.15-.0065*H[:j]
 mach=V[:j]/np.sqrt(1.4*287.05287*temp)
 pressure=rho(H[:j])*287.05287*temp
 cas=340.294*np.sqrt(5*((1+pressure/101325*((1+.2*mach**2)**3.5-1))**(2/7)-1))/K
 stats=[min(L[:j]),max(L[:j]),max(C[:j]),max(cas),max(mach),max(abs(phi)),max(rate),max(smooth),one[np.argmax(smooth)]]
 t,H,V,x,y,V0=[arr[:n0]for arr in (t,H,V,x,y,V0)]
 dn=dy*(y[-1]-y1[-1]);de=dx*(x[-1]-x1[-1])
 # Report fixed-time displacement, even if the model needs a mathematical continuation below sea level.
 output=[]
 vals=list(predict(tab[0,0],x1[0],y1[0],tab[0,1],av[0]+w1[0]))
 orig=vals.copy()
 for epoch in (0.,8.027):
  i=abs(t-epoch).argmin()
  vals.extend(predict(t[i],x[i],y[i],H[i],air[i]+W[i]))
  k=ks[i];orig.extend(predict(t[i],x1[k],y1[k],tab[k,1],av[k]+w1[k]))
  output.extend([(V[i]-V0[i])/K,H[i]-H0[i],-(V[i]-V0[i])*A[i,2]/F])
 output.extend([H[-1],(V[-1]-V0[-1])/K,de,dn,np.hypot(de,dn),*stats,t_sea,sea_m,*vals,gate(orig),gate(vals)])
 if mode=='ERA5' and not blur:assert abs(gate(orig)-.54079708)<.00002
 if mode=='still' and span==1:
  assert abs(H[-1])<.1 and np.hypot(de,dn)<.5,(mode,span,start,output)
 return [mode,span,start,*[round(float(v),5)for v in output]]
def run():
 controls();trials();radio_test()
 z=np.load('locked.npz')
 out=[]
 for k in ['still','ERA5','R1','R2']:
  for span in (1,4):
   for start in [-120.,0.]:
    out.append(simulate(z,k,span,start))
 for blur in [120.,250.]:
  v=simulate(z,'ERA5',1,-120.,blur=blur);v[0]='ERA5-width'+str(int(2*blur));out.append(v)
 with open('dynamic.csv','w') as f:
  w=csv.writer(f);w.writerow('wind stride start dv1_kt dh1_m dsink1_fpm dv2_kt dh2_m dsink2_fpm final_h_m dvf_kt east_m north_m horizontal_m min_n max_n max_cl kcas mach abs_bank raw_rate_dps sec_rate_dps one_sec_start sea_s sea_m prev_us prev_hz first_us first_hz second_us second_hz frozen_score score'.split());w.writerows(out)
if __name__=='__main__':run()
