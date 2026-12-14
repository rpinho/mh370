from native import *
from compare import dist,output,med,pct
from scipy.spatial import cKDTree
def project(p):
 x,y=np.radians(p).T
 return 6371*np.c_[np.cos(y)*np.cos(x),np.cos(y)*np.sin(x),np.sin(y)]
def infer(u,v):
 k=cKDTree(project(u));return k.query(project(v))
cfg=[('reference',1,0,20,0,.1),('extra25',1,0,25,0,.1),('taper25',1,0,25,-4,.1),('wind',0,.012,20,0,.1),('current',0,0,0,0,0)]
def origins():
 rs=sorted(read('mapped'),key=lambda r:float(r['lat']))
 assert len(rs)==313
 groups=dict(A=(92.69278,-34.81045),SE=(92.435,-35.87),index12062=(92.67003,-34.83235),ref=(92.8,-35.6))
 for k,p in [('south',rs[0]),('north',rs[-1])]:groups[k]=float(p['lon']),float(p['lat'])
 return groups
def run6(root):
 groups=origins()
 base,wind=load('ocean.npz');w,_=stokes()
 rng=np.random.default_rng(370739)
 n=1024;azi=rng.uniform(-180,180,n);rad=10000*np.sqrt(rng.random(n))
 xy=np.concatenate([np.stack(G.fwd(np.full(n,x),np.full(n,y),azi,rad)[:2],axis=1) for x,y in groups.values()])
 out=np.empty((len(cfg),4,2,len(groups),n,4))
 for j,(dx,dtstep)in enumerate([(4,3),(4,1),(1,3),(1,1)]):
  ocean=fields(root,2,dx,dtstep)
  for k,(tag,wc,frac,theta,low,extra)in enumerate(cfg):
   for jj,h in enumerate([.0625,.03125]):
    r=integrate((ocean,wind),xy,30,h=h,start=1/72,weight=wc,wave=w,theta=theta,frac=frac,low=low,extra=extra)
    out[k,j,jj]=r.reshape(len(groups),n,4)
   print(j,tag,flush=True)
 np.save('disks.npy',out)
def analyze():
 v=np.load('disks.npy');groups=origins();nm=list(groups);t=v[...,0:2]
 rr=[];scores=[]
 for i,(scenario,*_)in enumerate(cfg):
  for j,tag in enumerate(['coarse','daily','spatial','native']):
   for a,name in enumerate(nm):
    use=(v[i,:,:,a,:,3]==0).all((0,1))
    orig=t[i,0,1,a,use];x=t[i,j,1,a,use]
    changes=dist(x,orig);dt=dist(x,t[i,j,0,a,use])
    rr.append(dict(scenario=scenario,grid=tag,site=name,n=use.sum(),lat=round(x[:,1].mean(),6),lon=round(x[:,0].mean(),6),centroid_km=round(float(dist(x.mean(0),orig.mean(0))),5),shift=med(changes),p95=pct(changes),step95=pct(dt)))
   for a,b in [(0,1),(0,2),(0,3),(4,5)]:
    # Fit the coarse-grid template to even-indexed releases and test alternate forcing on odd indices.
    for fit in [0,j] if j else [0]:
     valid=(v[i,:,:,a,:,3]==0).all((0,1))&(v[i,:,:,b,:,3]==0).all((0,1))
     train=valid&(np.arange(len(valid))%2==0);test=valid&~train
     trainA=t[i,fit,1,a,train];trainB=t[i,fit,1,b,train]
     acc=[]
     for z in (a,b):
      held=t[i,j,1,z,test]
      ds=infer(trainA,held)[0]-infer(trainB,held)[0]
      acc.append(np.mean((ds<0)if z==a else(ds>0)))
     scores.append(dict(scenario=scenario,grid=tag,trained='same' if fit==j else 'coarse',a=nm[a],b=nm[b],n=test.sum(),a_correct=round(acc[0],5),b_correct=round(acc[1],5),balanced=round(np.mean(acc),5)))
 output('displacements',rr);output('transfer',scores)
if __name__=='__main__':run6(Path(sys.argv[1]));analyze()
