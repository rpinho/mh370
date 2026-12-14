from independent import *
def windows():
 z=read('native');s=read('samples');rows=[]
 for n,x,y in centers():
  raw=[r for r in z if r['pair']==n and float(r['shift'])==0]
  cli=[q for q in raw if int(q['cross'])==0]
  side=[q for q in raw if int(q['cross'])!=0]
  ctr=next(q for q in cli if int(q['along'])==0)
  neighbors=[q for q in cli if int(q['along'])!=0]
  print(n,len(cli),len(side),'all full central supports',[min(float(q['support'])for q in cli),max(float(q['support'])for q in cli)])
  for key in ['mean','sd','detrend','levels','rhoX','rhoY','rhoA','rhoB','rough']:
   c=float(ctr[key]);other=np.array([float(q[key])for q in neighbors]);sides=np.array([float(q[key])for q in side])
   rows.append(dict(pair=n,k=key,c=c,median=np.median(other),low=other.min(),high=other.max(),side=np.median(sides),nCtrlGE=sum(other>=c)))
  for key in ['mean','sd','detrend','levels','texture','hi','lo','corrA','corrB','rowRepeat','colRepeat']:
   vals=[]
   for deg,w in [(45,180),(43,180),(47,180),(45,120),(45,240)]:
    r=[q for q in s if q['pair']==n and int(q['width'])==w and int(q['angle'])==deg and int(q['cross'])==0]
    a=[float(q[key])for q in r if int(q['along'])]
    v=next(float(q[key])for q in r if not int(q['along']))
    vals.append((v,np.median(a),v-np.median(a),min(a)<=v<=max(a)))
   print(key,'nominal center/median',np.round(vals[0][:2],3),'difference min/max',np.round(np.array(vals)[:,2].min(),4),np.round(np.array(vals)[:,2].max(),4),'inside',sum(q[3]for q in vals))
  # held-out sides versus middle. Classify rows by nearest absolute distance to control median
  keys=['mean','levels','detrend','rough']
  for q in cli:
   other=[o for o in cli if o!=q]
   midpoint=np.array([[float(o[k])for k in keys]for o in other])
   outer=np.array([[float(o[k])for k in keys]for o in side])
   v=np.array([float(q[k])for k in keys])
   scale=np.std(np.vstack([midpoint,outer]),0)
   if not int(q['along']):
    da=np.linalg.norm((v-np.median(midpoint,0))/scale)
    db=np.linalg.norm((v-np.median(outer,0))/scale)
    print(n,'relative separation',da,db)
 save('central',rows)
def pick():
 rng=np.random.default_rng(65217)
 for n,x,y in centers():
  A,B,Z=rawgrid(x,y)
  U=(abs(A)<=1500)&(abs(B)<=90)
  bad=(Z[U]==0)|(Z[U]==256)
  print(n,'central zeros',bad.sum(),len(bad),'inside ±15 m',sum(abs(B[U][bad])<15))
  # random contiguous 20 m differences compared to observed pair of endpoints and family-corrected maxima
  z=[q for q in read('profiles')if q['pair']==n]
  offsets=np.array([int(q['offset'])for q in z])
  signal=np.array([float(q['along_avg'])for q in z])
  span={'C5':450,'C7':165,'C8':175}[n]
  off=offsets[:-1]+10
  delta=abs(np.diff(signal))
  use=[np.flatnonzero(abs(off-j)<70)for j in [-span,span]]
  roll=rng.integers(0,len(delta),4096)
  L,R=[np.max(delta[((k[None,:]+roll[:,None])%len(delta))],1)for k in use]
  l,r=[max(delta[k])for k in use]
  print(n,'4096 cyclic nulls, either as strong',sum(np.maximum(L,R)>=max(l,r)),'both as strong',sum(np.minimum(L,R)>=min(l,r)))
if __name__=='__main__':windows();pick()
