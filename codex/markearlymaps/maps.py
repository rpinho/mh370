import numpy as np
from PIL import Image
from scipy.ndimage import convolve,distance_transform_edt
from pyproj import Transformer
from pathlib import Path
import csv
# Native image pixel centers, x right, y down. Top row 32 S, middle 34 S, bottom 36 S.
fid={
'2-5':[(145,55),(353,55),(562,58),(149,298),None,(555,302),(150,540),(349,540),(548,544)],
'5-33':[(121,30),(338,30),(555,33),(124,284),None,(548,289),(126,539),(333,539),(541,543)],
'7-33':[(140,12),(372,11.5),(605,16),None,None,None,(145,558),(367,558),(588,562)],
'8-36':[(138,36.5),(332,36.5),(525,40),None,None,None,(143,491),(327,491),(512,495)]}
ll=np.array([[lo,la] for la in [-32,-34,-36] for lo in [92,94,96]])
tr=Transformer.from_crs(4326,32746,always_xy=True)
def xy(z):return (np.array(tr.transform(*z.T)).T-[500000,6200000])/1000
def fit(z,p,q,mode=0):
 def features(x):
  a,b=(x-[94,-34]).T
  if mode==2:return np.stack([a,b,a*b,a*a,a*0+1],axis=1)
  return np.c_[xy(x),np.ones(len(x))]
 m=features(z);u=features(q)
 if mode==0:return np.stack([u[:,[i,2]]@np.linalg.lstsq(m[:,[i,2]],p[:,i],rcond=None)[0] for i in [0,1]],axis=1)
 return u@np.linalg.lstsq(m,p,rcond=None)[0]
def loo(z,p,k):
 return np.array([fit(np.delete(z,i,axis=0),np.delete(p,i,axis=0),z[i:i+1],k)[0]-p[i] for i in range(len(z))])
def rms(a):return np.mean(np.sum(a*a,axis=-1),axis=-1)**.5
def trial(z,obs):
 rng=np.random.default_rng(7194)
 m=xy(z)
 def evaluate(y):
  mu=m.mean(0);ym=y.mean(1,keepdims=True)
  scale=np.sum((m-mu)*(y-ym),axis=1)/np.sum((m-mu)**2,axis=0)
  return (rms((m-mu)*scale[:,None,:]+ym-y)<=2)&(scale[:,0]>0)&(scale[:,1]<0)
 # Random nonidentity permutations. Requiring north up and east right rejects reflections.
 idx=np.array([rng.permutation(len(m)) for i in range(5000)])
 idx=idx[(idx!=np.arange(len(m))).any(1)][:4000]
 assert len(idx)==4000
 positive=m*rng.uniform(.95,1.3,(4000,1,2))*[1,-1]+rng.normal(300,5,(4000,1,2))+rng.uniform(-.65,.65,(4000,len(m),2))
 assert evaluate(positive).all() and not evaluate(obs[idx]).any()
 assert np.allclose(fit(z,obs,z),np.stack([np.polyval(np.polyfit(m[:,i],obs[:,i],1),m[:,i]) for i in (0,1)],axis=1))
def mask(im,t):
 raw=np.linalg.norm(im-[170,208,195],axis=2)<=t
 return raw & (convolve(raw.astype(int),np.ones((3,3),int))>=5)
def colorchecks():
 rng=np.random.default_rng(2591)
 n=4000
 art=np.zeros((n*7,7,3),int)+[60,105,151]
 patch=art.reshape(n,7,7,3)
 patch[:,2:5,2:5]=[170,208,195]+rng.integers(-8,9,(n,3,3,3))
 assert mask(art,15).reshape(n,7,7)[:,3,3].all()
 patch[:,2:5,2:5]=[66,106,152]+rng.integers(-15,16,(n,3,3,3))
 patch[:,3,3]=[170,208,195]
 assert not mask(art,50).any()
def main():
 g=np.load('master_grid_2x2nm.npz')
 sites=[(39,8),(43,8),(45,9),(44,9),(46,9)]
 def block(i,j):return np.column_stack([g[k][5*i:5*i+5,5*j:5*j+5].flatten() for k in ('lon_grid','lat_grid')]).astype(float)
 assert np.allclose(np.stack([block(*v)[12] for v in sites[:2]]),[[93.43317,-34.65942],[94.01051,-34.19192]],rtol=0,atol=.000006)
 colorchecks()
 with open('results.csv','w') as f:
  w=csv.writer(f,lineterminator='\n')
  w.writerow('week i j lon lat x y center_hit hits25 center_near_px min_near_px km_per_px model_shift_px low3 high3 low6 high6'.split())
  for n,marks in fid.items():
   z=ll[[r is not None for r in marks]];p=np.array([r for r in marks if r is not None],float)
   trial(z,p)
   print(n,'n',len(z),'train and LOO rms, LOO max px')
   for k in [0,1,2]:
    d=loo(z,p,k)
    print(k, np.round([rms(fit(z,p,z,k)-p),rms(d),np.linalg.norm(d,axis=1).max()],3))
   assert np.linalg.norm(loo(z,p,0),axis=1).max()<3
   scale=np.sum((xy(z)-xy(z).mean(0))*(p-p.mean(0)),axis=0)/np.sum((xy(z)-xy(z).mean(0))**2,axis=0)
   km=1/np.mean(abs(scale))
   im=np.array(Image.open(n+'.jpeg')).astype(int)
   ms=[mask(im,t) for t in [15,30,50]]
   # Retrospective real patch regression checks. Three southern positives and three northern changes.
   U,V=np.rint(fit(z,p,np.array([[92.5,-35.85],[92.7,-35.7],[93,-35.45],[94.5,-33.12],[95,-32.75],[95.4,-32.5]]))).astype(int).T
   assert ms[1][V,U].tolist()==[True]*3+[n in ('7-33','8-36')]*3
   dt=distance_transform_edt(~ms[1])
   for i,j in sites:
    pts=block(i,j)
    regs=np.array([fit(z,p,pts,k) for k in (0,1,2)])
    px=regs[0]
    x,y=np.rint(px).astype(int).T
    hits=ms[1][y,x]
    out=[]
    for r in (3,6):
     jitter=np.array([(a,b) for a in range(-r,r+1) for b in range(-r,r+1)])
     X,Y=np.rint(regs[:,None,:,:]+jitter[None,:,None,:]).astype(int).reshape(-1,25,2).transpose(2,0,1)
     assert X.min()>=0 and Y.min()>=0 and X.max()<im.shape[1] and Y.max()<im.shape[0]
     out.extend([ms[0][Y,X].sum(1).min(),ms[2][Y,X].sum(1).max()])
    w.writerow([n.split('-')[0],i,j,*np.round(pts[12],6),*np.round(px[12],2),int(hits[12]),int(hits.sum()),round(dt[y[12],x[12]],2),round(dt[y,x].min(),2),round(km,3),round(np.linalg.norm(regs-px,axis=2).max(),2),*out])
 print('Controls per map 4000 injections and 4000 nonidentity pair permutations. Color controls 4000 patches and 4000 isolated specks.')
if __name__=='__main__':main()
