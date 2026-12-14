from timing import *
from scipy.optimize import minimize_scalar,brentq
def closest(x,y,h,t,ep,us):
 # direct ellipsoid height intersection
 s=state(-30.584+delay*t,ep)[0];r=C*(us+495679)/2.e6-norm(s-ground)
 def lon(z):
  a,b=vec(0,z,h)[[0,2]]
  cos=(a*a+norm(s[:2])**2+(s[-1]-b)**2-r*r)/(2*a*norm(s[:2]))
  return np.rad2deg(np.arctan2(s[1],s[0])+np.arccos(cos))
 def f(z):return g.inv(x,y,lon(z),z)[2]
 result=minimize_scalar(f,bounds=(y-1,y+1),method='bounded',options={'xatol':1.e-10})
 a,b=lon(result.x),result.x
 assert abs(terms(a,b,h,t,ep)[0]-us)<1.e-5
 assert abs(brentq(lambda lon:terms(lon,b,h,t,ep)[0]-us,85,91)-a)<1.e-7
 return result.fun,a,b
def run():
 group=list(csv.DictReader(open('certificate.csv')))
 out=[]
 for cal in ('A','B','both'):
  for shift in (-500,0,500):
   for ep in ('linear','hermite'):
    for k in (3,4,5,6,10):
     r=min([r for r in group if r['case']==str(k) and r['ep']==ep and r['scale']=='1'and r['cal']==cal and r['gate']=='weak'and int(r['offset'])==shift],key=lambda r:float(r['tail_m']))
     h=[float(r['z0']),float(r['z1'])];dist=[float(r['d0']),float(r['d1'])]
     loss=[]
     for t in (0,1):
      us=max(row[2]for row in lines(1,cal)if row[t]==1)
      d,x,y=closest(*target,h[t],t,ep,us)
      lower=(us-terms(*target,h[t],t,ep)[0])/(2.e6/C*np.sqrt(1-(bounds(ep,55000,t)[2]/uplink)**2)*(1+Z/R))
      assert d>=lower-.1
      loss.append(d-lower)
      out.append(dict(k=k,ep=ep,cal=cal,shift=shift,t=t,h=h[t],us=us,lon=x,lat=y,residual_km=(d-dist[t])/1e3,extra_m=d-lower))
     if k==5 and shift==0:print(cal,ep,'case 5 individual-only exact residual',np.round([q['residual_km']for q in out[-2:]],3),'extra m',np.round(loss,1))
 print('all single-signal closest arc inversions',len(out),'min and max slack',np.round([min(q['extra_m']for q in out),max(q['extra_m']for q in out)],3))
 save('inversion',out)
if __name__=='__main__':run()
