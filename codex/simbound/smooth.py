from bounds import *

def cells(p,method,dt):
 t=np.arange(len(p));w={'w1':1,'w2':2,'w4':4}.get(method)
 if w:
  knots=t[:-w]+w/2;v=(p[w:]-p[:-w])/w
  fn=lambda x:interp(knots,v,x)
 else:
  knots=t
  fn=(PchipInterpolator if method=='pchip' else CubicSpline)(t,p).derivative()
 z=np.unique(np.r_[knots[knots<=knots[-1]-dt],(knots-dt)[knots-dt>=knots[0]]])
 # Quadratic Bernstein coefficients of interval velocities. Add midpoints for conditioning.
 a,b=z[:-1],z[1:]
 def coeff(offset):
  l=fn(a+offset);r=fn(b+offset);mid=fn((a+b)/2+offset)
  return np.stack([l,2*mid-(l+r)/2,r],axis=1)
 return a,b,coeff(0),coeff(dt)
def stress():
 out=[];coef=constants('spline',500)
 for method in ['w1','w2','w4','pchip','cubic']:
  for i,p in dataset():
   for dt in [7.,8.,lag,9.]:
    a,b,v,u=cells(p,method,dt)
    assert max(norm(v).max(),norm(u).max())<400
    lo,hi=envelope(v-u,u,coef)
    # For convex upper and concave lower, all Bernstein control coefficients bound the whole curve.
    peak=hi.max(axis=1);witness=lo[:,[0,2]].max(axis=1)
    can=bool(witness.max()>184 and hi[0,0]<184)
    assert can==(i in [3,4,5,6,10]) or dt!=lag
    rem=len(p)-1-dt-a
    out.append(dict(method=method,case=i,lag=dt,peak_outer=round(peak.max(),5),peak_inner=round(witness.max(),5),cross=int(can),
     max_with_496=round(peak[rem>=496.75].max(initial=-1),5),
     max_with_556=round(peak[rem>=556.75].max(initial=-1),5),
     latest_remaining132=round(rem[peak>=132].max(initial=-1),5),
     latest_remaining152=round(rem[peak>=152].max(initial=-1),5),
     latest_remaining184=round(rem[peak>=184].max(initial=-1),5)))
 save('stress',out)
 for dt in [lag,7.,8.,9.]:
  for m in ['w1','w2','w4','pchip','cubic']:
   z=[r for r in out if r['lag']==dt and r['method']==m]
   print(dt,m,'definite crossings',sum(q['cross'] for q in z),'max 496/556 / max remaining at 132/152/184',*[max(q[k]for q in z)for k in ['max_with_496','max_with_556','latest_remaining132','latest_remaining152','latest_remaining184']])
if __name__=='__main__':stress()
