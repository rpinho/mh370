from geometry import *
axes=np.load('axes.npz')
def limits(a):
 # A band around all nodes intersects a parallel in a union of longitude intervals.
 # For radii >= 5 NM the intervals are contiguous here. Return its two outer limits.
 radii=p['off_edges'][9:]*N/R
 n=np.searchsorted(dy,a-0.68);m=np.searchsorted(dy,a+0.68)
 Y=dy[n:m];X=dx[n:m]
 h=(np.sin(radii[:,None]/2)**2-np.sin((Y-a)*D/2)**2)/(np.cos(D*a)*np.cos(D*Y))
 z=np.degrees(2*np.arcsin(np.sqrt(np.maximum(0,h))))
 west=np.min(np.where(h>=0,X-z,1e3),axis=1)
 east=np.max(np.where(h>=0,X+z,-1e3),axis=1)
 out=np.r_[west[::-1],ref(a),east]
 assert np.all(np.diff(out)>0)
 return out
def area(n):
 a=np.zeros((60,16));b=a.copy()
 for i,la in enumerate(lat):
  k=i//4+25
  X=axes['x%d'%k];Y=axes['y%d'%k];w=.5*(X[1]-X[0]);h=.5*(Y[0]-Y[1])
  assert Y[-1]-h<=-k-1+1e-10 and Y[0]+h>=-k-1e-10
  for v in la+((np.arange(n)+.5)/n-.5)*.25:
   z=limits(v)
   wt=(D*R)**2*np.cos(v*D)*.25/n
   a[i]+=np.diff(z)*wt
   b[i]+=np.diff(np.clip(z,X[0]-w,X[-1]+w))*wt
 return a,b
def main():
 prior=area(32)
 a,b=area(128)
 print('convergence',*[abs(old-new).max()for old,new in zip(prior,[a,b])])
 frac=(a-b)/a;sample=grid['area_km2']
 print('total intended, absent, fraction, affected',a.sum(),(a-b).sum(),frac.max(),(frac>1.e-6).sum(),(frac>.1).sum())
 print('pixel residual',np.percentile(abs(sample/b-1),[50,95,100]))
 print('worst',np.unravel_index(frac.argmax(),frac.shape))
 rows=[]
 for i,j in np.ndindex(a.shape):
  rows.append(dict(row=i,col=j,lat=lat[i],off=off[j],intended=a[i,j],inside=b[i,j],sampled=sample[i,j],outside=a[i,j]-b[i,j],fraction=frac[i,j],pod=grid['pod_eff'][i,j]))
 wr('support',rows)
 for k in range(1,4):
  z=p['r%d_prior'%k];q=p['r%d_post'%k];pd=p['pod_eff']
  print(k,'missing prior, max miss, min miss, actual, largest affected cell share',np.sum(z*frac),np.sum(z*(1-(1-frac)*pd)),np.sum(z*(1-(1-frac)*pd-frac)),np.sum(z*(1-pd)),q[frac>1.e-6].max())
if __name__=='__main__':main()
