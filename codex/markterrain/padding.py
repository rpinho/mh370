from setupgrid import *
from rays import critical
def check():
 rows=[];q0=list(csv.DictReader(open('lines.csv')))
 for s in range(10):
  P=local(s);lon,lat=pixels(s)
  a,_,_,_,e,_=GP['trans']
  xy=np.vstack([np.column_stack(P(lon+dx*a,lat+dy*e))for dx in (-.5,.5)for dy in (-.5,.5)])
  cuts=[q for q in q0 if q['outer_m']=='160'and q['buffer_m']=='50'and q['view']=='0' and int(q['site'])==s]
  A,B=[np.array(P(*[float(cuts[-1][u+'_'+k])for k in ['lon','lat']]))for u in ['start','end']]
  U=(B-A)/np.linalg.norm(B-A);V=np.array([-U[1],U[0]])
  p=xy[np.argmax(xy@V)]+50*V;D=(p-A)@V
  assert D>0 and D<=160+1.e-5 and 0<(p-A)@U<np.linalg.norm(B-A)
  q=p-D*V
  # No earlier line in the fixed example can do better at this support point.
  assert D+96>160
  origin=ij(*P(*q,inverse=True));goal=ij(*P(*p,inverse=True))
  z=sample(origin)-sample(goal)
  for H in [0,20,40,80]:
   dflat=np.sqrt(160**2-H**2)
   W=dflat-40
   wt=np.ptp(xy@V)+100
   N=max(1,1+int(np.ceil((wt-W)/(.8*W))))
   first=(xy@V).min()-50
   center=first+wt/2
   span=np.ptp(xy@U)+600
   L=sum(span+np.hypot((xy@U).min()-300,C)+np.hypot((xy@U).max()+300,C)for C in center+(np.arange(N)-(N-1)/2)*.8*W-(dflat+40)/2)
   worst=[]
   for kind in ['bi','diag','anti']:
    for shift in [(0,0),(0,.5),(0,-.5),(.5,0),(-.5,0)]:
     req,dz=critical((origin+shift)[None,:],(goal+shift)[None,:],kind)
     assert H==0 or req[0]<H
     worst.append(np.hypot(D,H+dz[0]))
   rows.append(dict(site=s,H=H,distance=D,flat_slant=np.hypot(D,H),slant=np.hypot(D,H+z),min_slant=min(worst),max_slant=max(worst),n_fail=sum(np.array(worst)>160),old_N=len(cuts),flat_N=N,flat_length=L,flat_overlap=1-96/W))
 save('padding.csv',rows)
 for H in [0,20,40,80]:
  a=[r for r in rows if r['H']==H];L=sum(q['flat_length']for q in a);N=sum(q['flat_N']for q in a)
  if H==0:assert N==32 and abs(L-69214.62)<.01
  if H==20:assert a[1]["n_fail"]==15 and N==33
  if H==80:assert sum(q["n_fail"]>0 for q in a)==6 and N==40
  print(H,N,L,65-3-129.5856/3.665-L/(1852*3)-N*5/60,[(q['site'],q['n_fail'])for q in a if q['n_fail']>0])
if __name__=='__main__':check()
