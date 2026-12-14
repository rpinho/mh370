from core import *
from extrapolate import horizon
from scipy.optimize import brentq
def run():
 rows=[]
 for k,p in data():
  if k not in [3,4,5,6,10]:continue
  dv=np.diff(p,n=2,axis=0);final=p[-1]-p[-2]
  h=p[-1,2];s=-final[-1];u=norm(final[:2]);top=dv[:,2].max();cap=norm(dv[:,:2]).max()
  for scale in (1.,1.25,1.5,2.):
   a=top*scale;c=cap*scale
   vertical,seconds,r=horizon(h,s,u,0,a,c)
   # independent admissible: known one-second displacement. Any future T before contact requires
   # h+.1524 - T*(s-.3048) + a*T*(1+T)/2 >=0 for all intervening times.
   if seconds>=0:
    b=brentq(lambda t:h+.1524-t*(s-.3048)+a*t*(1+t)/2,0,vertical/a)
    assert abs(b-seconds)<1.e-5
   print(k,scale,round(a,3),round(c,3),round(seconds,3),round(r,2))
   for goal in [2000,5000,7200,10000]:
    min_time=brentq(lambda t:(u+4*np.sqrt(2))*t+c*t*(1+t)/2-goal,0,100.)
    tcrit=min(min_time,((h+.1524)+np.sqrt((h+.1524)**2+(h+.1524)*(s-.3048)))/(s-.3048))
    acrit=2*((s-.3048)*tcrit-(h+.1524))/(tcrit*(1+tcrit))
    rows.append(dict(k=k,scale=scale,zmax=a,hmax=c,tailmax=r,goal=goal,minimum_time=min_time,critical_time=tcrit,needed_vertical=acrit,ratio=acrit/top))
    if r>=0 and r<goal:assert a<acrit
 save('requirements',rows)
if __name__=='__main__':run()
