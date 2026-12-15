from pathlib import Path
import os,sys,csv
outdir=Path.cwd();os.chdir('../joint_ref');sys.path.insert(0,str(Path.cwd()))
from radio import *
T=18659.928;dt=19169.416-120-T;c=299792458.;f=1646652500.;g=3615152500.
def scalar(x,y):return (x*y).sum(-1)
def proj(x,y):return scalar(x,y)/norm(x)
def calc(pt,G,n,v,dh):
 S=ephem(T);U=ephem(T,1);V=v+n*dh[:,None]
 b=150-38-252+(f*(proj(S-pt,V-U)-proj(ideal-G,v))-g*proj(S-perth,U))/c
 d=2e6/c*(norm(S-pt)+norm(S-perth))-495679-18040
 def phase(t):
  sat=ephem(T+t)
  return (f*(norm(sat-pt-t*V)-norm(ideal-G-t*v))+g*norm(sat-perth))/c
 alt=150-38-252-(phase(.2)-phase(-.2))/.4
 assert np.max(abs(b-alt))<.0001
 return d,b
def exercise(G,n,h,v):
 rng=np.random.default_rng(1815);rate=rng.uniform(-20,5,4096)
 pt=G+n*(h-rng.uniform(0,2800,len(rate)))[:,None]
 a=calc(pt,G,n,v,np.zeros_like(rate))[1]
 b=calc(pt,G,n,v,rate)[1]
 inv=(b-a)*c/f/proj(ephem(T)-pt,n)
 assert np.max(abs(inv-rate))<1e-8
 assert np.sum(abs(inv-np.roll(rate,1))<1e-6)==0
def run():
 rng=[];out=[]
 for r in rows('results'):
  if (r['mode'],r['n'],r['lat'])!=('ray','960','-37.75'):continue
  key=r['w']+'_'+r['kind'];pos=position(r,weather(r['w']),16384)
  a,b,h=pos(np.array([T-.2,T,T+.2]));N=(a[1]-b[1])/h[1];v0=(a[2]-a[0])/.4;up=scalar(v0,N);vel=v0-up*N
  exercise(b[1],N,h[1],vel)
  S=norm(vel);k=f/c*proj(ephem(T)-a[1],N)
  ref=[z for z in csv.DictReader(open('residuals.csv')) if z['case']==key and float(z['utc_s'])==T][0]
  base=float(ref['freq_hz'])
  print(key,'Hz/m/s',round(k,4),'max extra sink 7,14,14+5',*[round((base+j)/k,4)for j in (7,14,19)])
  L,D,K,M=np.meshgrid(np.arange(901),[180,300,450,600,900],[0,20,40,60],[0,1],indexing='ij')
  L,D,K,M=[j.ravel()for j in (L,D,K,M)]
  e=np.maximum(L-dt,0)
  z=np.clip(e/D,0,1)
  loss=2743.2*np.where(M==0,z,.5-.5*np.cos(z*np.pi))
  sink=2743.2/D*np.where(M==0,1,.5*np.pi*np.sin(z*np.pi))*((z>0)&(z<1))
  speed=K*1852/3600*(e>0)
  # Back up on the same geodesic by retarding the horizontal path clock.
  # Use the actual locally measured initial speed for that parameterization.
  tau=T-speed*e/S
  p0,G,H=pos(tau);n=(p0-G)/H[:,None]
  vv=(pos(tau+.2)[0]-pos(tau-.2)[0])/.4
  V=(vv-scalar(vv,n)[:,None]*n)*(1-speed/S)[:,None]
  P=G+n*(H-loss)[:,None]
  d,u=calc(P,G,n,V,up-sink)
  assert max(abs(u[e==0]-base))<.0001 and max(abs(d[e==0]-float(ref['delay_us'])))<.0001
  def runs(ids):
   if not len(ids):return '-'
   return '/'.join(str(j[0])+'-'+str(j[-1])for j in np.split(ids,np.where(np.diff(ids)>1)[0]+1))
  for D0 in np.unique(D):
   for K0 in np.unique(K):
    for M0 in np.unique(M):
     sel=(D==D0)&(K==K0)&(M==M0)
     val=[runs(L[sel&(abs(u)<=g0)&(abs(d)<=58)]) for g0 in [7,14,19]]
     out.append([key,D0,K0,['linear','cosine'][M0],*val])
     if K0==0 and key=='R1_tas':print(*out[-1])
     for L0 in [300,600,900]:
      j,=np.where(sel&(L==L0))[0]
      rng.append([key,D0,K0,M0,L0,*[round(x[j],4)for x in (sink,loss,d,u)]])
 with (outdir/'intervals.csv').open('w')as f1:
  w=csv.writer(f1);w.writerow('case duration_s loss_kt shape hz7 hz14 hz14plus5'.split());w.writerows(out)
 with (outdir/'examples.csv').open('w')as f1:
  w=csv.writer(f1);w.writerow('case duration_s loss_kt cosine lead_s sink_mps drop_m delay_us frequency_hz'.split());w.writerows(rng)
if __name__=='__main__':run()
