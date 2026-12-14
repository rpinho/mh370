from models import *
def challenge():
 # Exploratory cut. These were noticed after looking and are correlated.
 high=peak&internal&(moon>10000)&(z>=20)
 rows=[]
 for name,u in [('brighter',high),('brighter_screened',high&(z<=70)),('high',high&(z>=30)),('angle',off&(abs(zen-zen[T])<10)),('train',train),('held',held)]:
  y=B[u][:,core]/noise[u,None]
  errors=[np.median(fit(y,bank(w)[0])[0]**2)for w in [.1,.15,.2,.25,.3,.35,.4,.5]]
  rows.append(dict(label=name,n=sum(u),neighbor=sum(u&(zn>=zn[T])),ratio=sum(u&(ratio>=ratio[T])),**{'sigma_'+str(w):round(q0,5)for w,q0 in zip([.1,.15,.2,.25,.3,.35,.4,.5],errors)}))
 write('direction_width',rows)
 # Perpendicular edge deficits as a possible poor match
 neg=B[:,neighbors].min(axis=1)/noise
 perp=(B[:,5,4]+B[:,5,6])/(2*noise)
 # Use a uniform detector orientation for all spots with a strongest +row witness.
 rows=[]
 for name,u in [('all',off),('training',train),('night',held),('upward_in_image_index',off&(di==1)&(dj==0)),('allAboveneighbor',off&(zn>=zn[T])),('stronger_up',off&(zn>=zn[T])&(di==1)&(dj==0)),('same',same)]:
  rows.append(dict(name=name,n=sum(u),targetMin=round(neg[T],5),asLow=sum(u&(neg<=neg[T])),targetPerp=round(perp[T],5),perpAsLow=sum(u&(perp<=perp[T])),lowerBoth=sum(u&(neg<=neg[T])&(perp<=perp[T]))))
 write('deficit',rows)
if __name__=='__main__':challenge()
def robust():
 x=A[:,5,:]
 seq=A[:,:,5]
 rows=[]
 for name,y,sign in [('fixed_columns',A[:,5,:],0),('fixed_rows',A[:,:,5],1),('lower_of_axes',None,2)]:
  for method in ('median','sameLine','absolute','relative'):
   vals=[]
   for p in (x,seq):
    test=(p[:,4]+p[:,6])/2
    den=noise
    base=bg
    if method=='sameLine':
     base=np.median(p[:,np.abs(np.arange(11)-5)>1],axis=1)
    if method=='relative':den=np.maximum(c,1.e-8)
    if method=='absolute':den=np.ones_like(noise)
    vals.append((test-base)/den)
   score=vals[sign]if sign<2 else np.minimum(*vals)
   u=peak&dark&contrast
   tighter=peak&internal&(moon>10000)
   rows.append(dict(axis=name,method=method,target=round(score[T],6),smallerPeer=sum(off&(score<=score[T])),smallerBroad=sum(u&(score<=score[T])),broadN=sum(u),smallerAll=sum(tighter&(score<=score[T])),allN=sum(tighter),smallerChannel=sum(same&(score<=score[T]))))
 write('challenges',rows)
if __name__=='__main__':robust()
def physical():
 # Could a positive point alone leave the two flanking pixels as dim as observed?
 pad=B[same]/noise[same,None,None]
 left=pad[:,5,4];right=pad[:,5,6]
 low=((B[T,5,4]+B[T,5,6])/2/noise[T])
 rows=[]
 for w in [.10,.15,.20,.25,.30,.35,.4,.5]:
  m,d=bank(w)
  err,k,yp=fit(B[[T]][:,core]/noise[T],m)
  H=m[k[0]].reshape(5,5)*z[T]/m[k[0],12]
  needed=low-(H[2,1]+H[2,3])/2
  hits=sum((left+right)/2<=needed)
  rows.append(dict(width=w,flankSignal=round(low-needed,5),requiredBg=round(needed,5),lowEnough=hits,total=len(left)))
 write('flankstress',rows)
if __name__=='__main__':physical()
