from models import *
def run():
 # Distinct 11x11 patches. Greedy deterministic ordering by native column.
 ks=np.where(same)[0]
 chosen=[];seen={}
 for h in ks[np.lexsort((j[ks],i[ks]))]:
  if j[h]>=seen.get(i[h],-1)+11:
   chosen.append(h);seen[i[h]]=j[h]
 pair=np.zeros(len(z),bool);pair[chosen]=True
 # Check whether departures in adjacent row persist after subtracting separate row medians.
 # Background estimate from 8 flanking points in each row.
 rows=[]
 for mode in ('annulus','byRow','rowPlusCol','trimmedAnnulus'):
  b=A[ks]
  quads=A[:,4:7,4:7]
  if mode=='annulus':adj=quads-bg[:,None,None]
  if mode=='byRow':
   ids=abs(np.arange(-5,6))>1
   adj=quads-np.median(A[:,4:7,:][:,:,ids],axis=2,keepdims=True)
  if mode=='rowPlusCol':
   ids=abs(np.arange(-5,6))>1
   adj=quads-np.median(A[:,4:7,:][:,:,ids],axis=2,keepdims=True)-np.median(A[:,ids,:][:,:,4:7],axis=1,keepdims=True)+bg[:,None,None]
  if mode=='trimmedAnnulus':
   adj=quads-np.sort(A[:,ring],axis=1)[:,10:-10].mean(axis=1)[:,None,None]
  adj=adj/noise[:,None,None]
  best=adj[:,maxd[4:7,4:7]==1].max(axis=1)
  for label,pool in [('channel',same),('disjoint',pair),('darkSea',off),('sameNight',held),('higherCenter',same&(z>1)),('bgMatched',same&(abs(bg-bg[T])<.05)&(abs(noise-noise[T])<.02))]:
   rows.append(dict(method=mode,pool=label,N=sum(pool),targetMax=round(best[T],6),asStrong=sum(pool&(best>=best[T]-1e-9)),sameDirection=sum(pool&(adj[:,2,1]>=best[T]-1e-9)),median=round(np.median(best[pool]),6)))
 write('sensitivity',rows)
 # Fit shape and compare to real peaks via standardized local nearest-neighbor distances.
 # Leave central value aside. Similar radiance scale is already controlled.
 x=B[:,neighbors]/noise[:,None]
 y=x[[T]]
 euclidean=cdist(y,x[off]).ravel();peers=np.where(off)[0]
 # 5x5 chi with robust per-chip scaling differing from central normalization
 y=B[:,core]/noise[:,None]
 out=[]
 for n,sub in (('3x3',x),('5x5',y)):
  for label,ref,ids in (('matched',train,held),('raw',same,held)):
   refid=np.where(ref)[0]
   rows=cdist(sub[np.r_[T,np.where(ids)[0]]],sub[refid])
   for k in [1,3,10]:
    loss=np.partition(rows,k-1,axis=1)[:,k-1]
    out.append(dict(chip=n,reference=label,k=k,target=round(loss[0],6),lower=sum(loss[1:]<loss[0]),sameN=sum(ids),nearest=refid[rows[0].argmin()]))
 write('reference',out)
if __name__=='__main__':run()
