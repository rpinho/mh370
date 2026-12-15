from model import *
from prior import preturn,aero,atmos,cas
from glide import G
from scipy.optimize import brentq
from dataclasses import replace
def build(sec,kt,tag='A',step=.2,poststep=.3,hold_override=None,cached=None,slope=3.2):
 q=Model(tas=kt,h=1900,heading=0,turn=26,roll=10,recovery=16,cd0=.024,k=.047)
 def f(a):return simulate(replace(q,glide=a),5.,1.).t[-1]-DELTA-sec
 if cached is None:
  # A too-shallow profile can stall before crossing. Require a real sign bracket.
  upper=3.5
  assert f(upper)<0
  for low in np.arange(3.2,1.05,-.1):
   try:res=f(low)
   except ValueError:continue
   if res>0:break
   upper=low
  else:return None,['','','','','','',False]
  angle=brentq(f,low,upper)
  q=replace(q,glide=angle)
  post=trace(q,5.,simulate(q,5.,poststep),.06)
  assert abs(post[-1,0]-DELTA-sec)<.01
 else:angle,post=cached
 hold=float(rows(root/'fastcheck/examples.csv')[int(tag=='B')]['pre_turn_hold_s'])
 if hold_override is not None:hold=float(hold_override)
 _,r,gam,bank=preturn(q,*sites['13102'],deg=slope,beta=30.,seconds=hold,end=-5.,off=120.,roll=10.,step=step)
 if tag=="cache":return angle,post
 a=[]
 for t in np.r_[np.arange(-PREV,-120.,1.),np.arange(-120,0.,.1)]:
  h,v,p,e,n=r.sol(max(-120,t))
  if t < -120:e+=v*(t+120)*math.sin(p);n+=v*(t+120)*math.cos(p)
  gg,dg=gam(t);phi=bank(t);load,cl,dr=aero(q,h,v,gg,dg,phi)
  a.append([t,h,v/K,p/D,e,n,v*math.sin(gg)/FPM,phi/D,G*load*math.sin(phi)/v/math.cos(gg)/D,load,cl,v/atmos(h)[2],cas(h,v)])
 tr=np.vstack([a,post[:,:13]])
 ok=(tr[:,12].max()<330 and tr[:,11].max()<.85 and tr[:,10].max()<1.2 and tr[:,9].min()>.1 and tr[:,9].max()<2 and abs(tr[:,8]).max()<3)
 return tr[:,:7],[round(angle,6),*np.round([tr[:,12].max(),tr[:,10].max(),tr[:,9].min(),tr[:,9].max(),abs(tr[:,8]).max()],6),bool(ok)]
def run():
 fields=winds();heads=np.arange(250,331)
 with open('polar.csv','w')as f:
  w=csv.writer(f);w.writerow('sec kt tag glide kcas cl min_n max_n turn valid site dst alt both head count'.split())
  for kt in [233,225,217]:
   for sec in [140,160,180,200,220]:
    tr,diag=build(sec,kt)
    row=[sec,kt,'A',*diag]
    if not diag[-1]:w.writerow(row)
    else:
     for k,p in sites.items():
      sig=np.array([fly(fields[j],p,tr,heads)[0]for j in ('R1','R2','ERA5')])
      dst,alt=[score(sig,m).max(axis=0)for m in ['DST','alternative']]
      m=np.maximum(dst,alt)
      w.writerow([*row,k,round(dst.min(),6),round(alt.min(),6),round(m.min(),6),heads[m.argmin()],sum(m<=1)])
    f.flush()
if __name__=='__main__':run()
