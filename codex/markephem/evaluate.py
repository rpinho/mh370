import numpy as np,fitz,sys,csv,itertools,math
from scipy.interpolate import CubicHermiteSpline
sys.path.insert(0,'../../markaltref/src')
import model as m
np.set_printoptions(precision=7,suppress=True)
rng=np.random.default_rng(7123054)
doc=fitz.open('../../markstartup15/src/raw/inmarsat.pdf')
s=doc[9].get_text().replace('·','.').replace('−','-')
r=s[s.index('16:30:00'):s.index('Figure 8.',s.index('16:30:00'))].strip().split()
r=np.array(r).reshape(-1,7)
time=np.array([((int(q[:2])+12)%24-12)*3600+int(q[3:5])*60-1200 for q in r[:,0]],float)
assert len(time)==11 and np.all(np.diff(time)>0)
p,v=np.split(r[:,1:].astype(float)*1000,2,axis=1)
assert np.allclose(m.sat,p[-2:]) and np.allclose(m.vel,v[-2:])
T=m.seconds;dt=np.diff(time)[:,None];dx=np.diff(p,axis=0)
e=dx-dt*(v[1:]+v[:-1])/2
print('Last displacement errors m',e[-1])
print('Default Hz margins',m.slack(m.predict(m.LON,m.LAT)))
def interp(tt,vv,at):
 return np.stack([np.polyval(np.polyfit(tt,yy,len(tt)-1),at)for yy in vv.T],axis=-1)
def velocity(deg):
 c=np.polyfit(time[-deg-1:],v[-deg-1:],deg)
 def ev(t):return np.stack([np.polyval(z,t)for z in c.T],axis=-1)
 def area(t):return np.stack([np.polyval(np.polyint(z),t)for z in c.T],axis=-1)
 return p[-1]+area(T),ev(T),area(-600)+dx[-1]
with open('withhold.csv','w')as f:
 w=csv.writer(f);w.writerow(['time','seconds_before','seconds_after','method','vx_error','vy_error','vz_error','norm_m_s'])
 for j in range(1,len(p)-1):
  z=[j-1,j+1]
  vals={'Hermite':CubicHermiteSpline(time[z],p[z],v[z])(time[j],1),'linearV':interp(time[z],v[z],time[j])}
  for deg in [2,3]:
   rows=np.sort(np.argsort(abs(time-time[j]))[1:deg+2])
   vals['poly%d'%deg]=interp(time[rows],v[rows],time[j])
  for k,h in vals.items():
   err=h-v[j];w.writerow([r[j,0],*dt[j-1:j+1,0].astype(int),k,*err,np.linalg.norm(err)])
for k in [1,2,3]:print('Integrated mismatch m',k,velocity(k)[-1])
# independent Fourier-free explicit Hermite basis using local coordinate before last knot
def herm(p,v):
 t=(T[:,None]+600)/600
 a,b=p[...,0:1,:],p[...,1:2,:];c,d=v[...,0:1,:],v[...,1:2,:]
 q=b-a-300*(c+d)
 P=b+(600*(t-1))*(d+.5*(t-1)*(d-c))+q*((3-2*t)*t*t-1)
 V=c+(d-c)*t+q*(t*(1-t)/100)
 return P,V
# branch in which the printed velocity endpoints are linear with exact integrated displacement
def lin(p,v):
 h=T[:,None]
 a=(v[...,1:2,:]-v[...,0:1,:])/600
 return p[...,1:2,:]+h*(v[...,1:2,:]+.5*h*a),v[...,1:2,:]+h*a
P,E,N,L=m.surface(*m.advance(m.LON,m.LAT,m.az,m.dist))
X=P+m.H[:,None]*L
z=m.U[:,0:1]*E+m.U[:,1:2]*N
W=z+m.W[:,None]*L
corr=m.dot(z,m.direction(m.fixed-P))
def pred(x,u):
 air=X-x;ground=m.station-x
 da=np.linalg.norm(air,axis=-1);dg=np.linalg.norm(ground,axis=-1)
 fr=112+m.warm+m.u*(np.sum((u-W)*air,axis=-1)/da-corr)+m.d*np.sum(u*ground,axis=-1)/dg
 return np.concatenate([2e6/m.C*(da+dg)-495679,fr],axis=-1)
orig=pred(m.S,m.V)
assert np.allclose(orig,m.predict(m.LON,m.LAT),rtol=0,atol=1e-9)
pp,vv=herm(p[-2:],v[-2:])
assert abs(pp-m.S[0]).max()<2e-8 and abs(vv-m.V[0]).max()<1e-10
def intervals(out):
 # allowable added common correction, intersect all ephemeris rows, both epochs
 e=m.observed-out[...,2:]
 return np.max(e-18,axis=(-1,-2)),np.min(e+28,axis=(-1,-2))
def stats(A):
 F=A-orig[0]
 return np.column_stack([F,F[...,2]-F[...,3],np.min(np.minimum(18-(m.observed-A[...,2:]),28+(m.observed-A[...,2:])),axis=-1)])
for i in range(1,4):
 q=pred(*velocity(i)[:2]);print('Integrated timing & Hz changes, contrast, slack',i,stats(q[None,:]))
print('linear extrapolated',stats(orig[1:]))
pairs=np.stack([orig[0],orig[1]]+[pred(*velocity(i)[:2]) for i in range(1,4)])
print('Common shift interval, all five',intervals(pairs))
def draw(a):return p[-2:]+50*a[...,:6].reshape(-1,2,3),v[-2:]+.005*a[...,6:].reshape(-1,2,3)
def analyze(label,a):
 P0,V0=draw(a)
 f=pred(*herm(P0,V0))
 extrap=pred(P0[:,1:]+T[:,None]*V0[:,1:],np.broadcast_to(V0[:,1:],(len(a),2,3)))
 qq=np.stack([f,extrap],axis=1)
 l,h=intervals(qq)
 bias=stats(f)
 print(label,'n',len(a),'min',bias.min(axis=0),'max',bias.max(axis=0),'timing worst',m.timing(qq).max())
 print('interval widths',min(h-l),max(h-l),'same offset pass',sum((l<=0)&(h>=0)),'refit pass',sum(l<=h))
 return bias
corners=np.array(list(itertools.product([-1.,1.],repeat=12)))
a=rng.uniform(-1,1,(16384,12))
for j,lab in [(np.ones(12),'all'),(np.r_[np.ones(6),np.zeros(6)],'pos'),(np.r_[np.zeros(6),np.ones(6)],'vel')]:
 b=analyze(lab+' corners',np.unique(corners*j,axis=0))
 if lab=='all':
  ix=np.unique(np.r_[b.argmin(axis=0),b.argmax(axis=0)])
  np.savetxt('extremes.csv',np.c_[corners[ix],b[ix]],delimiter=',',fmt='%.10f',header='p0x,p0y,p0z,p1x,p1y,p1z,v0x,v0y,v0z,v1x,v1y,v1z,dt1,dt2,df1,df2,dcontrast,slack',comments='')
 analyze(lab+' sampled',a*j)
assert np.all(np.diff(time)==[900,600,600,4800,4500,3600,3600,3600,5400,600])
for key in ('Hermite','linearV','poly2','poly3'):
 vals=[float(row['norm_m_s']) for row in csv.DictReader(open('withhold.csv')) if row['method']==key]
 print('withheld error m/s',key,'median / max',np.median(vals),max(vals))
# independent scipy spline and finite difference for the 4096 enclosure corners
P0,V0=draw(corners)
fn=CubicHermiteSpline([-600.,0.],P0,V0,axis=1)
pp,vv=herm(P0,V0)
assert np.max(abs(fn(T)-pp))<3e-8
assert np.max(abs(fn(T,1)-vv))<1e-9
assert np.max(abs((fn(T+0.02)-fn(T-0.02))/.04-vv))<1e-6
# Independent link calculation by differencing path lengths with local linear motion
def path(h):
 Sat=pp+h*vv
 return m.u*m.norm(Sat-(X+W*h))+m.d*m.norm(Sat-m.station)
diff=-(path(.2)-path(-.2))/.4+112+m.warm-m.u*corr
freq=pred(pp,vv)[...,2:]
assert np.max(abs(freq-diff))<2e-6
print('4096 independent range-rate checks max Hz',np.max(abs(freq-diff)))
# injection of known x,y,z oscillations into velocities with position fixed at each observation
coef=-m.u*m.direction(pp-X)-m.d*m.direction(pp-m.station)
shift=rng.uniform(-1,1,coef.shape)
target=np.sum(coef*shift,axis=-1)
for label,test in [('injected',shift),('reverse',-shift),('shuffled',rng.permutation(shift))]:
 recovered=pred(pp,vv+test)[...,2:]-freq
 passed=np.sum(np.max(abs(target-recovered),axis=1)<1e-8)
 print(label,'pass of 4096',passed)
 if label=='injected':assert passed==4096
 else:assert passed<10
# Consistent endpoints with uniform velocity perturbations and midpoint choices within feasible position box.
for label,a0 in [('grid',corners),('sampled',a)]:
 v0=v[-2:]+a0[:,6:].reshape(-1,2,3)*.005
 disp=300*v0.sum(axis=1)
 lower=np.maximum(p[-1]-50,p[-2]-50+disp)
 upper=np.minimum(p[-1]+50,p[-2]+50+disp)
 assert np.all(lower<upper)
 end=(upper+lower)/2+(upper-lower)*a0[:,:3]/2
 p0=np.stack([end-disp,end],axis=1)
 assert np.max(abs(p0-p[-2:]))<=50.00001
 f0=pred(*lin(p0,v0))
 assert np.max(abs(f0-pred(*herm(p0,v0))))<1e-8
 b=stats(f0)
 q0=pred(end[:,None,:]+T[:,None]*v0[:,1:],np.broadcast_to(v0[:,1:],p0.shape))
 iv=intervals(np.stack([f0,q0],axis=1))
 # total common feasible interval at fixed extra first correction for both velocity treatments
 print('linked',label,'distinct',len(np.unique(np.c_[end,v0.reshape(len(a0),-1)],axis=0)),'min/max',b.min(axis=0),b.max(axis=0))
 print('linked both models','shift widths',min(iv[1]-iv[0]),max(iv[1]-iv[0]),'width feasible',sum(iv[0]<=iv[1]),'zero pass',sum((iv[0]<=0)&(iv[1]>=0)),'total',len(a0),'universal interval',max(iv[0]),min(iv[1]))
 print('linked integrated only','slack min max',b[:,-1].min(),b[:,-1].max(),'zero pass',sum(b[:,-1]>=0))
 if label=='grid':
  idx=np.unique(np.r_[b.argmin(axis=0),b.argmax(axis=0),iv[0].argmax(),iv[1].argmin()])
  np.savetxt('linked.csv',np.c_[(p0-p[-2:]).reshape(-1,6)[idx],(v0-v[-2:]).reshape(-1,6)[idx],b[idx],iv[0][idx],iv[1][idx]],delimiter=',',fmt='%.10f',header='dp0x,dp0y,dp0z,dp1x,dp1y,dp1z,dv0x,dv0y,dv0z,dv1x,dv1y,dv1z,dt1,dt2,df1,df2,dcontrast,slack,offset_min,offset_max',comments='')
# A bound for entire linearly linked box by controlling the change of direction.
# Use the printed final position as reference (keeping printed velocities).
pstar,vstar=lin(p[-2:],v[-2:])
nominal=pred(pstar,vstar)
def bound(A,vel):
 ray=pstar-A;R=m.norm(ray)
 # endpoint displacement <= 50 m per coordinate, propagated 31s
 delta=math.sqrt(3)*(50+31*.005)
 eta=math.sqrt(3)*.005
 unit=ray/R[:,None]
 # derivative of normalized vector has op norm 1/length
 return .005*np.sum(abs(unit),axis=-1)+delta*(m.norm(vstar-vel)+eta)/(R-delta)
rad=m.u*bound(X,W)+m.d*bound(m.station,0)
print('linear linked nominal residuals',m.observed-nominal[2:],'Hz radii',rad)
safety=np.minimum(18-m.observed+nominal[2:],28+m.observed-nominal[2:])-rad
print('linear linked certified analytic margins before numerical allowance',safety)
assert min(safety)>.004
# constructive examples strictly inside rounding intervals, not at half-unit ties
a0=.95*corners
v0=v[-2:]+a0[:,6:].reshape(-1,2,3)*.005
disp=300*v0.sum(axis=1)
end=(np.maximum(p[-1]-50,p[-2]-50+disp)+np.minimum(p[-1]+50,p[-2]+50+disp))/2
p0=np.stack([end-disp,end],axis=1)
assert np.max(abs(p0-p[-2:]))<50
f0=pred(*lin(p0,v0))
q0=pred(end[:,None,:]+T[:,None]*v0[:,1:],np.broadcast_to(v0[:,1:],p0.shape))
iv=intervals(np.stack([f0,q0],axis=1))
assert max(iv[0])>min(iv[1])
for i in [iv[0].argmax(),iv[1].argmin()]:
 print('strict example',v0[i]-v[-2:],p0[i]-p[-2:],iv[0][i],iv[1][i])
