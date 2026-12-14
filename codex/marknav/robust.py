from test import *
def run():
 z=np.asarray(Image.open('clean.png').convert('RGB')).astype(float)
 m=np.asarray(json.load(open('registered.json'))['etopatch'])
 inputs=sites()
 q=tran(list(inputs.values()),'32746')
 legend=[np.median(z[632:642,180:192],axis=(0,1)),np.median(z[651:662,180:192],axis=(0,1))]
 print('legend',np.asarray(legend).astype(int))
 blue0,gray0=legend
 # independent homogeneous inverse and dense pairwise distances, no k-d tree
 y,x=np.indices(z.shape[:2])
 for k,h in json.load(open('cleanfit.json')).items():
  f=np.c_[m,[0.,0.,1.]]@np.array(h).T
  land=np.c_[q,np.ones(len(q))]@f
  pix=land[:,:2]/land[:,2,None]
  i,j=np.rint(pix).astype(int).T
  for tol in [18,30,42]:
   L,n=ndi.label(np.linalg.norm(z-blue0,axis=-1)<tol)
   valid=L>0
   green=valid&(np.bincount(L.ravel())[L]>=128)
   raw=np.linalg.norm(z-gray0,axis=-1)<tol
   inv=np.linalg.inv(f)
   coords=np.c_[x[green],y[green],np.ones(green.sum())]@inv
   positions=coords[:,:2]/coords[:,2,None]
   d=np.sqrt(np.min(np.sum((positions[:,None]-q)**2,axis=2),axis=0))
   print(k,tol,'gray of 13',sum(raw[j,i][:-1]),'blue of 13',sum(green[j,i][:-1]),'Q blue',int(green[j[-1],i[-1]]),'km to blue',np.round(d,2))
   assert min(d[:-1])>8 and not green[j,i][:-1].any()
 # independent standard metrics by connected component controls
 rng=np.random.default_rng(3811)
 for n in [7,13]:
  blank=np.zeros((64,64),bool);blank[5:5+n,5:5+n]=1
  m=rng.integers(0,64,(4096,2));dets=0
  for a,b in m:
   mask=np.roll(blank,[a,b],[0,1])
   # Periodic displacement restored before connectivity to preserve border hypotheses.
   inv=np.roll(mask,[-a,-b],[0,1])
   labels,_=ndi.label(inv)
   dets+=int(max(np.bincount(labels.ravel())[1:])>=128)
  print(n,dets)
  assert dets==4096*(n==13)
if __name__=='__main__':run()
