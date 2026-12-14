from rays import *
def challenge(s):
 ids,o,p,d=make(s,0)
 n=max(ids)+1
 def best(v):
  y=np.full(n,np.inf);np.minimum.at(y,ids,v);return y
 H=20.
 lo=0.;hi=1.
 for _ in range(21):
  mid=(lo+hi)/2
  q=critical(o,p,up=2*d*mid)[0]
  if best(q).max()<H:lo=mid
  else:hi=mid
 assert abs(critical(o,p,up=np.zeros(len(d)))[0]-critical(o,p)[0]).max()<1e-8
 # Find a single-ray target where a 5 m positive bump can occlude that ray at 20 m height.
 keep=(np.bincount(ids)[ids]==1)
 distance=lambda u:np.linalg.norm(u,axis=-1)
 z0=sample(p);z1=sample(o)
 candidates=[]
 for t in [.16,.18,.2,.22,.24]:
  loc=p+t*(o-p)
  pixel=np.rint(loc)
  mid=sample(loc)
  # Inscribed radius in projected grid units. Symmetric negative lobe avoids the ray.
  rad=np.minimum.reduce([.5-abs(loc-pixel).max(axis=1),distance(loc-pixel),distance(loc-p),distance(loc-o)])
  line=z0+t*(z1-z0+H)
  for u,v in [(-.25,-.25),(-.25,.25),(.25,-.25),(.25,.25)]:
   neg=pixel+[u,v]
   nt=np.clip(((neg-p)*(o-p)).sum(1)/np.sum((o-p)**2,1),0,1)
   r=.95*np.minimum.reduce([rad,distance(loc-neg)/2,distance(neg-p-nt[:,None]*(o-p)),np.full(len(d),.25)])
   idx=np.argmax(np.where(keep&(mid+5>line),r,-1))
   if not (mid[idx]+5>line[idx] and keep[idx]):continue
   candidates.append((r[idx],idx,t,loc[idx],neg[idx],line[idx]-mid[idx]))
 rad,j,t,P,Q,gap=max(candidates,key=lambda q:q[0])
 assert rad>.05 and 0<gap<5 and np.all(np.rint(P)==np.rint(Q))
 # C^1 compact bumps. Area-integral cancels by translation in projected grid.
 def anomaly(x):
  bump=lambda a:np.maximum(0.,1-(distance(a)/rad)**2)**2
  return 5*(bump(x-P)-bump(x-Q))
 assert np.max(abs(anomaly(np.stack([p[j],o[j],np.rint(P)]))))<1e-8
 assert anomaly(P)==5 and anomaly(Q)==-5 and anomaly(P)>gap
 assert np.min(.5-abs(np.stack([P,Q])-np.rint(P)))>rad and distance(P-Q)>2*rad
 return dict(site=s,slope=lo,max_deg=np.degrees(np.arctan(lo)),pixel=ids[j],range_m=d[j],t=t,rad_cells=rad,rad_ground_approx_m=125*rad,sight_clearance=gap,target_i=p[j,0],target_j=p[j,1],observer_i=o[j,0],observer_j=o[j,1],pos_i=P[0],pos_j=P[1],neg_i=Q[0],neg_j=Q[1])
def lines():
 rows=[]
 for r in csv.DictReader(open('lines.csv')):
  if r['outer_m']!='160' or r['buffer_m']!='50':continue
  s=int(r['site']);P=local(s)
  a,b=[np.array(P(*[float(r[k+'_'+l])for l in ['lon','lat']]))for k in ['start','end']]
  d=np.linalg.norm(b-a)
  q=np.linspace(0,1,int(np.ceil(d/5))+1)
  xy=a[None,:]+q[:,None]*(b-a)[None,:]
  z=sample(ij(*P(*xy.T,inverse=True)))
  assert np.isfinite(z).all()
  r0=(z.max()-z.min());row=dict(site=s,view=int(r['view']),line=int(r['line']),length=d,min_depth=-z.max(),max_depth=-z.min(),relief=r0,min_deviation_if_constant=r0/2,high_above_start=z.max()-z[0],max_abs_tilt_deg=np.degrees(np.arctan(abs(np.diff(z)).max()*(len(z)-1)/d)),extra_length=np.hypot(d/(len(z)-1),np.diff(z)).sum()-d)
  rows.append(row)
 save('linescan.csv',rows)
if __name__=='__main__':
 save('blind.csv',[challenge(s)for s in range(10)]);lines()
