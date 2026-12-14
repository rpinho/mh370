from timing import *
data=np.load('fixes.npz');t,p=data['times'],data['xy'];a,b=coords()['A'],coords()['12062']
v=np.r_[np.inf,geo.inv(*p[:-1].T,*p[1:].T)[2]/926]
A,B,ab=distances(p,a,b,geo)
def stamp(i):return dt.datetime.fromtimestamp(t[i],dt.timezone.utc).strftime('%d %H:%M')
for j in [-1,-2,-3,-4,-5,-6,-7,-8,-9,-10,-11,-12,-13,-14,-15,-16,-17,-18,-19,-20,-21]:
 for cap in [2.5,3,4,99]:
  duration=(t[j]-t)/3600;ok=(duration>15)&(duration<=65)&(v<=cap)&(v[j]<=cap)
  sols=[]
  for i in np.flatnonzero(ok):
   d=min(A[i]+ab+B[j],B[i]+ab+A[j])
   sols.append((float(d/(duration[i]-15)),int(i),float((duration[i]-15-d/3.665)*60)))
  if j==-21 and cap==3:assert abs(min(sols)[0]-3.598961)<1e-6
  print(stamp(j),cap,len(sols),'feasible',sum(k>0 for _,_,k in sols),[(stamp(i),round(float(r),5),round(k,2))for r,i,k in sorted(sols)[:2]])
