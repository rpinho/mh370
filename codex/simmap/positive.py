from band import *
from exception import vectors
from features import view
def testbase():
 grids=[]
 for k,p in data():
  if k not in (3,4,5):continue
  window={3:(542.,551.),4:(406.,415.),5:(1865.,1874.)}[k]
  time,angle=np.meshgrid(np.arange(*window,.125),np.arange(0,720,15.))
  t=time.ravel();a=angle.ravel();s=np.where(a>=360,-1,1)
  q,v=vectors(p,'s2',t,a,s)
  grids.append((t,a%360,s,np.full(len(t),k),q,v))
 return tuple(np.concatenate(arr)for arr in zip(*grids))
def direct():
 D=dict(np.load('display.npz'))
 t,a,s,k,q,v=testbase();out=[]
 for ep in ['hermite','linear']:
  for y in np.arange(-40.,-24.9,.5):
   x,az=anchor(y,ep)
   b,f=exact(x,y,q,v,ep)
   # Predict additive timing shifts. Re-evaluate promising model and endpoint combinations at exact geodesic offsets.
   for scale in [1,2]:
    low,high=timing(b,b,scale)
    for ordinary in [False,True]:
     h=freq(f,f,ordinary)
     for i,cal in enumerate(['A','B','both']):
      for side in [-1,1]:
       dv=low[:,i]if side==-1 else high[:,i]
       dv=dv-side*1.0
       r=side*dv-np.maximum(0,h+0.3)*15
       ok=(h<2)&(low[:,i]<=high[:,i]-2)
       idx=np.flatnonzero(ok)
       ids=idx[np.argsort(-r[ok])[:96]]
       dist=dv[ids]*1000/5.19
       # two Newton steps for sea-level BTO, matching each predicted shift
       for iter_ in range(3):
        X,Y,_=g.fwd(*np.broadcast_arrays(x,y,az,dist))
        diff=terms(X,Y,0.,0,ep)[0]-18400-dv[ids]
        if iter_<2:dist=dist-diff*1000/5.19
       assert abs(diff).max()<.001
       bb,ff=exact(X,Y,q[ids],v[ids],ep)
       hz=freq(ff,ff,ordinary)
       m=abs(margins(bb)).max(-1)
       bt=m[:,i]if i<2 else m.max(-1)
       clean=(hz<=-1e-4)&(bt<scale)
       if not clean.any():continue
       j=np.argmax(np.where(clean,dist*side,-1e10));idx=ids[j]
       out.append(dict(ep=ep,y0=y,scale=scale,ordinary=ordinary,cal=cal,side=side,x=X[j],y=Y[j],km=dist[j]/1000,display=view(D,X[j:j+1],Y[j:j+1]).any(),k=k[idx],t=t[idx],theta=a[idx],sign=s[idx],b0=bb[j,0],b1=bb[j,1],f0=ff[j,0],f1=ff[j,1],freqmargin=hz[j],z=bt[j]))
   print(ep,y,len(out),flush=True)
 save('positive',out)
 for scale in [1,2]:
  for ordinary in [False,True]:
   for cal in ['A','B','both']:
    rows=[q for q in out if q['scale']==scale and q['ordinary']==ordinary and q['cal']==cal]
    print(scale,ordinary,cal,len(rows),sum(q['display']for q in rows),*[np.round(np.percentile([q['km']for q in rows if q['side']==s],[0,50,100]),3)for s in [-1,1]])
if __name__=='__main__':direct()
