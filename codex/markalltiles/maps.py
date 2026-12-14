from tile import *
import score as sc
g,r=sc.g,sc.r
sites=[(45,9),(43,8),(39,8),(63,15),(61,14)]
def blk(q,ij):return q[ij[0]*5:ij[0]*5+5,ij[1]*5:ij[1]*5+5]
def analyze():
 rows=[];fractions=[];fields=[]
 def record(key,pod):
  assert np.all((pod>=0)&(pod<1.0000001))
  for lab,b in sc.B.items():
   _,post,d,q=g.score(g.A,b,P=pod)
   z=g.blocks(post)
   i,j=r.top(z,1)[0];lat,lon=r.center(i,j)
   rows.append([key,lab,d,q,i,j,lat,lon,z[i,j],*[int((z>z[idx]).sum()+1)for idx in sites],*[z[idx]for idx in sites],*[post[x<=100].sum()for x in sc.dist]])
   if lab=='short':fields.append([key,i,j,lat,lon,*[blk(t,(i,j)).mean()for t in (L['mosaic_frac'],visible,chart,near,pod,has)]])
 L=sc.L
 Z=np.load('terrain.npy')
 slope,visible,chart,orig,near=Z
 has=np.isfinite(slope)
 assert abs(visible.mean(2)-np.load('tiles10_50.npy')[:,:,8]).max()<1e-6
 full=has.mean(2)
 flag=L['cnt']==0
 print('cropped cells now imaged',sum((visible.mean(2)[flag]>.5)),flag.sum(),'full visibility',np.mean(visible))
 for i,j in sites:
  fractions.append([i,j,*[blk(t,(i,j)).mean()for t in [L['cnt']>0,full,L['mosaic_frac'],visible,orig,chart,near]]])
 record('baseline',L['fill']);record('strip',L['strip'])
 for deg in [0,5,12,20]:
  S=np.where(has,slope,deg)
  A=visible*u.terrain_pod(S,.9,15,3.5)
  C=near*u.terrain_pod(S,.90,18,4)
  D=u.terrain_pod(S,.85,18,4)
  for name,m in [('line',orig),('chart',chart)]:
   B=m*D
   ind=1-((1-A)*(1-B)*(1-C)).mean(2)
   record(name+str(deg),ind)
   if deg==0:
    source=L['strip' if name=='chart'else 'fill']
    record(name+'_outside',np.where(flag,ind,source))
    record(name+'_oldonly',np.where(flag,source+(1-source)*A.mean(2),source))
    record(name+'_norecent',1-((1-A)*(1-B)).mean(2))
    record(name+'_dep',np.maximum(np.maximum(A,B),C).mean(2))
    for scale in [.5,.75,1.1]:record(name+'_scale'+str(scale),1-((1-scale*A)*(1-B)*(1-C)).mean(2))
    for x in [0,.25,.5,.75,1]:
     record(name+'_new'+str(x),1-((1-A)*(1-B)*(1-x*C)).mean(2))
 for file in sorted(Path('.').glob('tiles*.npy')):
  z=np.load(file)
  bits=np.arange(16)
  for name,b in [('chart',2),('line',4)]:
   p=1-(1-.8*((bits&1)>0))*(1-.8*((bits&b)>0))*(1-.8*((bits&8)>0))
   record(file.stem+'_'+name,z[:,:,11:]@p)
 write('cases','key prior pdet glide i j lat lon peak rank45 rank43 rank39 rank63 rank61 mass45 mass43 mass39 mass63 mass61 reg63 reg39 reg43 reg61',rows)
 write('fractions','i j tile_present terrain_valid old_mosaic image_visible line trace recent',fractions)
 write('winners','key i j lat lon mosaic visible trace recent detect terrain',fields)
if __name__=='__main__':analyze()
