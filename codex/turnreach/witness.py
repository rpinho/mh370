from narrow import *
from scipy.optimize import brentq
def path(a,i,u,m):
 g=audit.g
 def km(pt,ref):return g.inv(*pt,*ref)[2]/1000
 def go(p0,p1,d):return g.fwd(*p0,g.inv(*p0,*p1)[0],d*1000)[:2]
 start,end=p[a:a+2];mid=go(start,end,km(start,end)/2)
 def position(d):return go(mid,q[i],d)
 def windows(d):
  pt=position(d)
  x=km(start,pt)
  return min(x/S,(x+(u-S)*m)/u),.5-km(pt,end)/u
 def test(d):
  lo,hi=windows(d);return lo-hi
 if test(0)>0:return None
 d=brentq(test,0,u/2)
 return d,windows,position
def construct(i,a,b,u,m,L,over):
 X,Y=path(a,i,u,m),path(b,i,u,m)
 if X is None or Y is None:return
 d,W,P=X;e,Z,Q=Y
 x=W(d)[1];y=Z(e)[0]
 if (b-a)/2+y-x>L:
  # Ease both excursions until they can share one event offset in their own interval.
  if (b-a)/2!=L:return
  def gap(t):return Z(e*t)[0]-W(d*t)[1]
  if gap(0)>0:return
  t=brentq(gap,0,1);d*=t;e*=t
  x=W(d)[1];y=Z(e)[0]
 hours=(b-a)/2+y-x
 def km(pt,ref):return audit.g.inv(*pt,*ref)[2]/1000
 for j,pt,v in [(a,P(d),x),(b,Q(e),y)]:
  if j==0 or km(p[j-1],p[j])>u/2-(u-S)*max(0,m-v)+1e-8:return
  assert km(p[j],pt)<=u*v-(u-S)*min(m,v)+1e-8
  assert km(pt,p[j+1])<=u*(.5-v)+1e-8
 assert hours<=L+1e-9
 spare=(hours-over)*R-km(P(d),q[i])-km(Q(e),q[i])
 return dict(row=i,i=rows[i]['i'],turn=rows[i]['mode'],hold=rows[i]['duration'],kind=rows[i]['kind'],ship_kmh=u,life=L,overhead_h=over,handling_min=round(m*60),
  launch_fix=a,launch_stamp=stamp(a/2),launch_offset_s=round(x*3600,8),launch_lon=round(P(d)[0],12),launch_lat=round(P(d)[1],12),
  pickup_fix=b,pickup_stamp=stamp(b/2),pickup_offset_s=round(y*3600,8),pickup_lon=round(Q(e)[0],12),pickup_lat=round(Q(e)[1],12),hours=round(hours,9),spare_km=round(spare,8))
if __name__=='__main__':
 witnesses=[];bounds=[]
 for earth,audit.g in [('WGS84',Geod(ellps='WGS84')),('sphere',Geod(a=6371008.8,f=0))]:
  D=audit.dist(q[:,None],p)
  for u in [50,17*1.852]:
   for L,over in [(76,9),(65,0)]:
    for m in [0,5,10,15,20,25,30]:
     zz=narrow(D,u,L,m/60,over);z=[(i,a,b,timed(D,i,a,b,u,m/60,L,over)) for i,a,b,_ in zz];z=[r for r in z if r[-1]>-1e-9];n=len(set(i for i,*rest in z))
     out=[]
     for i in sorted(set(a[0]for a in z)):
      v=[construct(i,a,b,u,m/60,L,over) for k,a,b,_ in z if k==i]
      v=[r for r in v if r]
      if not v:continue
      w=max(v,key=lambda r:r['spare_km'])
      if w['spare_km']>=0:out.append(w)
     assert n==len(out)
     witnesses.extend([dict(earth=earth,**r) for r in out])
     bounds.append(dict(earth=earth,ship_kmh=u,life=L,overhead_h=over,handling_min=m,upper=n,witnesses=len(out)))
     if n:print(earth,u,L,m,n,len(out),[(r['row'],round(r['spare_km'],3))for r in out])
 write('offgrid',witnesses);write('handling',bounds)
