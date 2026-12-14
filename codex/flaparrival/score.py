from transfer import *
from itertools import combinations
names=list(origins())
def measurements(files,kind):
 out=[];diff=[];inputs=[]
 ref=np.load('../raw/13-1-1-coarse.npy')
 for p in files:
  a=np.load(p)
  assert a.shape==ref.shape==(6,4096,11)
  inputs.append([str(p),hashlib.sha256(p.read_bytes()).hexdigest()])
  for i,(name,z) in enumerate(zip(names,a)):
   gone=z[:,3]>0
   for endpoint,flag,orig in [('primary',z[:,4]<=100,ref[i,:,4]<=100),('near',z[:,4]<=50,ref[i,:,4]<=50),('wide',z[:,4]<=200,ref[i,:,4]<=200),('late',z[:,6]<=100,ref[i,:,6]<=100),('east',z[:,7]<=100,ref[i,:,7]<=100),('cross',z[:,10]>=0,ref[i,:,10]>=0)]:
    survived=~gone
    out.append([p.stem,name,endpoint,len(z),flag.sum(),(flag&orig).sum(),(orig&~flag).sum(),(~orig&flag).sum(),(gone&~flag).sum(),(gone|flag).sum(),(z[:,3]==2).sum(),(z[:,3]==1).sum(),(flag&survived).sum(),survived.sum()])
  for i,j in combinations(range(6),2):
   for ep,col in [('primary',4),('east',7),('cross',10)]:
    h=a[:,:,col]>=0 if col==10 else a[:,:,col]<=100
    d=h[j].astype(float)-h[i].astype(float)
    sd=d.std(ddof=1)/np.sqrt(len(d));base=(a[[i,j],:,3]==0).all(0)
    # Common random paths are a Monte Carlo device, not observed replicates.
    gap=(a[[i,j],:,3]>0)&~h[[i,j]]
    diff.append([p.stem,names[i],names[j],ep,int(d.sum()),round(sd*len(d),4),base.sum(),int(d[base].sum()),int(d.sum()-gap[0].sum()),int(d.sum()+gap[1].sum())])
 save(kind+'-counts','case site endpoint n hits retained lost gained censored_miss upper dry exit hits_complete complete',out)
 save(kind+'-diff','case first second endpoint change mc_se paired_complete change_complete min_change max_change',diff)
 save(kind+'-hash','file sha256',inputs)
if __name__=='__main__':
 for k,count in [('13',5),('17',9)]:
  files=sorted(Path('../raw').glob(k+'-*.npy'))
  if len(files)==count:measurements(files,'m'+k)
