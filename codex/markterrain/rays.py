from setupgrid import *
def critical(o,p,kind='bi',z=Z,up=None):
 # Straight horizontal path in native projected grid coordinates from target to observer.
 # Each interpolation patch is quadratic along that path.
 b=p;d=o-p;dp=d[:,0];dq=d[:,1]
 assert abs(d).max()<2
 knots=[np.zeros(len(d)),np.ones(len(d))]
 axes=[(b[:,0],dp),(b[:,1],dq)]
 if kind=='diag':axes.append((b[:,0]-b[:,1],dp-dq))
 if kind=='anti':axes.append((b[:,0]+b[:,1],dp+dq))
 for a,v in axes:
  assert abs(v).max()<3
  for j in range(3):
   w=np.sign(v)*(np.mod(-np.sign(v)*a,1.)+j)
   when=np.where(v==0,1.,w/np.where(v!=0,v,1.))
   knots.append(when.clip(0,1))
 edges=np.sort(knots,axis=0)
 h0=sample(p,kind,z);h1=sample(o,kind,z)
 out=np.zeros(len(o))
 for i in range(len(edges)-1):
  L,R=edges[i:i+2]
  sel=R>L
  if not sel.any():continue
  coords=b[sel]+(.5*(L[sel]+R[sel]))[:,None]*d[sel]
  u,v=coords.astype(int).T
  x,y=(b[sel]-coords.astype(int)).T
  dx,dy=d[sel].T
  z0,z1,z2,z3=z[u,v],z[u+1,v],z[u,v+1],z[u+1,v+1]
  mix=z3+z0-z1-z2
  if kind=='bi':w=x*y;ww=dx*y+dy*x;www=dx*dy
  elif kind=='diag':
   f=coords[:,0]-u<coords[:,1]-v
   w=np.where(f,x,y);ww=np.where(f,dx,dy);www=0.
  elif kind=='anti':
   f=coords[:,0]-u+coords[:,1]-v>1
   w=np.where(f,x+y-1,0.);ww=np.where(f,dx+dy,0.);www=0.
  else:raise ValueError(kind)
  A=z0-h0[sel]+(z1-z0)*x+(z2-z0)*y+mix*w
  B=(z1-z0)*dx+(z2-z0)*dy+mix*ww-(h1[sel]-h0[sel])
  C=mix*www
  if up is not None:B+=up[sel];C-=up[sel]
  left=L[sel];right=R[sel]
  A=np.where(left<1e-9,0.,A)
  l=np.where(left>0,left,1)
  maxval=np.maximum(A/l+B+C*left,A/right+B+C*right)
  t=np.sqrt(np.maximum(0,A/np.where(C==0,1.,C)))
  maxval=np.maximum(maxval,np.where((A<0)&(C<0)&(left<t)&(t<right),B+2*C*t,-np.inf))
  out[sel]=np.maximum(out[sel],maxval)
 return out,h1-h0
def run():
 rows=[];individual=[]
 for s in range(10):
  for view in (0,1):
   ids,o,p,d=make(s,view)
   n=ids.max()+1
   def best(v):
    r=np.full(n,np.inf);np.minimum.at(r,ids,v);return r
   for kind in ['bi','diag','anti']:
    for half in [(0,0),(.5,0),(-.5,0),(0,.5),(0,-.5)]:
     req,delta=critical(o+half,p+half,kind)
     assert np.isfinite(req).all()
     val=best(req)
     for H in [20,40,80]:
      r=np.hypot(d,H+delta)
      rr=best(np.where(req>=H,np.inf,r))
      flat=np.hypot(best(d),H)
      rows.append(dict(site=s,view=view,kind=kind,di=half[0],dj=half[1],height=H,N=n,rays=len(ids),worst_any_H=req.max(),worst_best_H=val.max(),blocked=np.sum(val>=H),max_cross_slope_deg=np.degrees(np.arctan(max(abs(delta/d)))),max_target_above=np.max(-delta),max_target_below=delta.max(),outer_needed=rr.max(),slant_fail=np.sum(rr>160),slant_fail_flat=np.sum(flat>160),beyond_flat=np.sum((rr>160)&(flat<=160)),saved=np.sum((rr<=160)&(flat>160))))
     if half==(0,0) and kind=='bi':
      j=np.argmax(val)
      a=np.where(ids==j)[0]
      b=a[np.argmin(req[a])]
      individual.append(dict(site=s,view=view,pixel=j,observer_i=o[b,0],observer_j=o[b,1],target_i=p[b,0],target_j=p[b,1],distance=d[b],critical=req[b],delta=delta[b]))
 save('rays.csv',rows);save('individual.csv',individual)
if __name__=='__main__':run()
