"""Check the saved dual vectors without using any minimizer or pyproj ECEF transform."""
from reach import *
from collections import defaultdict
def e(point):
 a=6378137
 f=1/298.257223563
 lon,lat=np.deg2rad(point)
 N=a/np.sqrt(1-f*(2-f)*np.sin(lat)**2)
 return np.array([N*np.cos(lat)*np.cos(lon),N*np.cos(lat)*np.sin(lon),N*(1-f)**2*np.sin(lat)])/1852
def certificate():
 p=get('J')[1]
 data=defaultdict(dict);margins=[]
 for row in csv.DictReader(open('proof.csv')):
  i,j,k=map(int,[row['hour'],row['mark'],row['sign']])
  slack,sec=int(row['meters']),int(row['sec'])
  delta=sec/3600
  u,v=[float(row[s])for s in ['start','end']]
  alpha,beta=np.array([float(row[s])for s in 'abcdef']).reshape(2,3)
  assert math.hypot(*(alpha+beta))<=1
  ymax=float(row['bound'])
  tau=15*1852/(.1*3600**2)
  def radius(z):return max(0,7.5*z,15*z-7.5*tau)+slack/1852
  for w in [u,v]:
   ba=radius(w-1/3+delta);bb=radius(1-w+delta)
   d=alpha@(e(marks[j])-e(p[i]))+beta@(e(marks[j])-e(p[i+1]))-math.hypot(*alpha)*ba-math.hypot(*beta)*bb
   margins.append(ymax-(k*w-d/U))
  data[slack,sec,i,j,k][u,v]=ymax
 assert min(margins)>-1e-9
 for (m,sec,i,j,k),bounds in data.items():
  q=sec/3600
  tau=15*1852/(.1*3600**2)
  knots=[-q,1/3-q,1/3+tau-q,1+q-tau,1+q]
  assert len(bounds)==4
  assert np.max(abs(np.array(sorted(bounds))-np.array(list(zip(knots[:-1],knots[1:])))))<1e-12
 print('pieces, worst numerical shortfall h',len(margins)//2,round(min(margins),10))
 # Use exhaustive interior distance, verify all qualifying cases from alternate vectorized screening in each region.
 T,_=allroutes(marks)
 d=dist(p[:,None,:],marks)
 for m,s in [(0,0),(142,0),(0,18)]:
  seconds=[]
  # For accel .1 and 20 min dwell, no valid all-site path has endpoints that far apart outside 32–66 hours.
  lo,le,ri=relax(d[:-1],d[1:],1,15,.1,1/3,m/1852,s/3600)
  for lag in range(32,67):
   n=len(lo)-lag
   cap=65-lo[:n,:,None]-lo[lag:,None,:]
   elapsed=lag-le[:n,:,None]-ri[lag:,None,:]
   budget=np.minimum(cap,elapsed)-33-T/U
   for i,first,last in np.argwhere(budget>=-3/60):
    j=i+lag
    def getf(k,g,t):return max(data[m,s,k,g,t].values())
    c=65+getf(i,first,0)+getf(j,last,0)
    free=lag+getf(i,first,-1)+getf(j,last,1)
    seconds.append(3600*(min(c,free)-33-T[first,last]/U))
  assert len(seconds)==2 and max(seconds)<0
  print('relaxed bound in seconds',m,s,round(max(seconds),5))
if __name__=='__main__':certificate()
