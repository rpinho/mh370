from models import *
def study():
 # Exact paired split simulated and uncontrolled empirical neighborhoods, same clipping test.
 choices=np.where(same)[0]
 out=[]
 t=direct_score(A[[T]])
 for kind0,ids in (('detectorMatched',choices),('arrayControl',np.where(plain&(moon>10000))[0]),
     ('unmatchedDarkSea',np.where(peak&(moon>10000))[0]),
     ('darkSimilarZenith',np.where(peak&(moon>10000)&(abs(zen-zen[T])<10))[0])):
  score=direct_score(A[ids])
  out.append(dict(group=kind0,n=len(ids),flankTail=sum(score[:,0]<=t[0,0]),eitherLowTail=sum(score[:,1]<=t[0,1]),
    highSameAxis=sum(score[:,2]>=t[0,2]),rawPerpTail=sum(score[:,3]<=t[0,3]),highAndLow=sum((score[:,2]>=t[0,2])&(score[:,0]<=t[0,0]))))
 # Inject split point and two impulses with flank test evaluated after noisy center selection.
 rows=[]
 for name in ('detectorMatched','arrayControl'):
  sel=same if name=='detectorMatched'else(plain&(moon>10000))
  y=direct_y(A[sel])
  for w in (0.,.15,.2,.25,.3,.35):
   if w:
    m,d=bank(w)
    _,k,_=fit(direct_y(A[[T]]),m)
    H=m[k[0]]*z[T]/m[k[0],12]
   else:
    H=np.zeros(25);H[12]=z[T];H[17]=zn[T]
   full=y+H[None,:]
   keep=(full.argmax(axis=1)==12)&(full[:,12]>=8)&(full[:,12]<20)
   low=(full[:,11]+full[:,13])*.5<=t[0,0]
   high=full[:,17]>=zn[T]
   rows.append(dict(pool=name,width=w,n=y.shape[0],selected=sum(keep),low=sum(low&keep),high=sum(high&keep),both=sum(low&high&keep)))
 write('alternate',out);write('planted',rows)
def direct_y(a):
 b,s=background(a)
 return (a[:,core]-b[:,None])/s[:,None]
def direct_score(a):
 b,s=background(a)
 x=(a-b[:,None,None])/s[:,None,None]
 flank=(x[:,5,4]+x[:,5,6])/2
 axis=(x[:,4,5]+x[:,6,5])/2
 return np.column_stack([flank,np.minimum(axis,flank),x[:,6,5],flank*s])
if __name__=='__main__':study()
