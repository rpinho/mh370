import radio
from radio import *
def near(x,y,ep,extra):
 k,m,T,V,Q=cells(ep)
 refs=np.array([np.nan]+[float(r['reference_s'])for r in read('clock')])
 retain=(T[:,0]<=refs[k]+60)&(T[:,2]>=refs[k]-60)
 assert set(k[retain])=={4,10}
 sub=subset(cells(ep),retain)
 widths=[]
 for step in [10,5,2,1,.5,.25]:
  if not len(sub[0]):break
  ok=[]
  for j in range(0,len(sub[0]),24):
   L,U,F,G=score((x,y),ep,subset(sub,slice(j,j+24)),extra,0,step,0,1,True)
   zd=np.maximum(margins(L),-margins(U)).max((-1,-2))
   ok.append(np.where(freq(F,G)<=1.e-7,zd,np.inf).min(1))
  sel=np.concatenate(ok)
  a,b=[set(sub[0][sel<=i+1.e-7]) for i in (1,2)]
  sub=subset(sub,sel<=2+1.e-7)
  widths.append(str(len(sub[0])))
  if step==.25 or len(sub[0])>2048:break
  sub=split(sub)
 return [' '.join(str(i) for i in sorted(t)) or '-' for t in (a,b)],step
import screenwide
boxes={int(t['component']):t for t in read('primary_enclosed')}
def bound(n,x,y):
 row=boxes[n]
 left,right=[84.98+float(row['col'+str(a)])*.000275 for a in (0,1)]
 north,south=[-32.61-float(row['row'+str(a)])*.000225 for a in (0,1)]
 assert left<=x<=right and south<=y<=north
 return int(np.ceil(np.hypot(max(right-x,x-left)*96000,max(north-y,y-south)*112000)))+1
out=[]
for n,x,y in screenwide.pts('primary_enclosed_refined'):
 d=bound(n,x,y)
 for ep in ['linear','hermite']:
  for ext in (2000,10000):
   (a,b),s=near(x,y,ep,ext+d)
   out.append(dict(id=n,envelope_m=d,continuation_m=ext,satellite=ep,nominal_cases=a,double_cases=b,last_step=s))
 print(n,d,[(t['nominal_cases'],t['double_cases']) for t in out[-4:]],flush=True)
save('allcenters',out)
