from grid import *
from config import classes
from scipy.ndimage import gaussian_filter
from scipy.signal import convolve2d
from pyproj import Geod
from scipy.stats import norm
from numpy import exp
wgs=Geod(ellps='WGS84')
ref=grid['post_base'].astype(float)
def center(i,j):
 a=i*5+2;b=j*5+2
 return y[a,b],x[a,b]
def top(z,n=10):
 return np.column_stack(np.unravel_index(np.argsort(z.ravel())[::-1][:n],z.shape))
ref10=top(blocks(ref));ri,rj=ref10[0];y0,x0=center(ri,rj)
names=[];results=[];details=[]
def record(label,a=A,b=B,like=L,c=.25,P=pod,joint=False):
 pre,post,det,q=score(a,b,like,c,P,joint)
 u=blocks(post);order=top(u)
 i,j=order[0];la1,lo1=center(i,j)
 delta=wgs.inv(x0,y0,lo1,la1)[2]/1000
 orig=u[tuple(ref10.T)].sum()
 r=1+int(np.sum(u>u[ri,rj]))
 results.append([label,det,q,la1,lo1,delta,u[i,j],r,u[ri,rj],orig,u[tuple(order.T)].sum(),sum(tuple(t) in set(map(tuple,ref10))for t in order),post[~grid['has_bathy']].sum(),.5*abs(post-ref).sum()])
 for rank,(i,j) in enumerate(order,1):details.append([label,rank,i,j,*center(i,j),u[i,j]])
 print(label,'Pdet,glide,peak,km,rank,original10,retained',*[round(float(results[-1][k]),4)for k in [1,2,3,4,5,7,9,11]],flush=True)
def save(name,header,rows):
 with open(name+'.csv','w')as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(header.split());w.writerows(rows)
def controls():
 assert np.isclose(blocks(ref).sum(),1)
 assert np.max(abs(normal(grid['prior_base'].astype(float)*(1-pod))-ref))<1e-9
 assert tuple(ref10[0])==(61,14)
 rng=np.random.default_rng(20261214)
 # 4096 planted and shifted block sums, corner and threshold tests
 for i in range(4096):
  r,c=rng.integers([430,110]);q=np.zeros((430,110));q[r,c]=1
  assert np.argmax(blocks(q))==r//5*22+c//5
  assert blocks(np.roll(q,5,1))[r//5,c//5]==0
  if i<128:
   v=rng.random((430,110));v[r,c]=0
   assert score(q,q,P=v)[1][r,c]==1
 rng=np.random.default_rng(835)
 a,b=rng.uniform(.01,.99,(2,8192))
 s=.25*(1-b)/(.75*(1-a)+.25*(1-b))
 assert np.max(abs(s/(1-s)-(1-b)/(3*(1-a))))<1e-11
 # Check the published top ten by cell index and rounding
 for row,(i,j)in zip(csv.DictReader(open('raw/top10_priority_squares.csv')),ref10,strict=True):
  assert (int(row['block_si']),int(row['block_di']))==(i,j)
  assert abs(float(row['post_prob_pct'])-100*blocks(ref)[i,j])<.000501
def shifts():
 # Complete windows only. Account for all 25 possible grid origins.
 allwin=convolve2d(ref,np.ones((5,5)),mode='valid')
 rows=[]
 for a,b in np.ndindex(5,5):
  windows=allwin[a::5,b::5];i,j=top(windows,1)[0];k,l=5*i+a+2,5*j+b+2
  rows.append([a,b,k,l,y[k,l],x[k,l],wgs.inv(x0,y0,x[k,l],y[k,l])[2]/1000,windows.max(),np.sort(windows.ravel())[-10:].sum()])
 assert abs(max(k[-2] for k in rows)-allwin.max())<1e-12
 save('origins','a b i j lat lon delta_km peak best10',rows)
 print('origin shifts >100 km',sum(r[-3]>100 for r in rows),'max',max(rows,key=lambda r:r[-2]))
def alternative():
 z=np.load('angles.npy')
 laa,loo=np.moveaxis(z,-1,0);ok=(laa>=-36.5)&(laa<=-28)
 aa=laa.ravel();bb=loo.ravel()
 ids=cKDTree(xyz(lo,la)).query(xyz(bb,aa),workers=3)[1]
 sc=dist[ids];dc=geo.inv(lo[ids],la[ids],bb,aa)[2]/1852*np.sign(sat(bb,aa)-sat(lo[ids],la[ids]))
 sc=sc.reshape(ok.shape);dc=dc.reshape(ok.shape)
 def hist(a,b,w,n=4):
  # Subcells for the 3 NM Gaussian. Pad to avoid edge reflection.
  r=9*n;edges=[np.linspace(q[0]-18,q[-1]+18,(len(q)-1)*n+2*r+1)for q in (s,d)]
  h=np.histogram2d(a.ravel(),b.ravel(),bins=edges,weights=w.ravel())[0]
  assert h.sum()>=.9999*w.sum()
  sm=gaussian_filter(h,1.5*n,mode='constant',truncate=5)
  return sm[r:-r,r:-r].reshape(430,n,110,n).sum((1,3))/w.sum()
 weights=normal(exp(np.maximum(-6*(chi-chi.min()),-30)))
 for n in [4,8]:
  grid0=hist(ss,dd,weights,n)
  print('hist original TV',n,abs(grid0-B).sum()/2)
  assert abs(grid0-B).sum()/2<.008
 angles=np.arange(-89.5,90,1)
 for tag,w in [('uniform',np.ones(180)),('central15',norm.pdf(angles,scale=15)),('central30',norm.pdf(angles,scale=30)),('central60',norm.pdf(angles,scale=60)),('odd',np.arange(180)%2),('even',1-np.arange(180)%2),('halfwidth',np.ones(180))]:
  a,b=sc[:180],dc[:180];weight=ok[:180]*(w[:,None]*weights)
  g=hist(a,b,weight,8 if tag=='halfwidth' else 4)
  print('retained',tag,weight.sum()/sum(w),g.sum())
  record('heading_'+tag,b=g)
 for k,tag in [(-2,'straight'),(-1,'rotated')]:
  record('heading_'+tag,b=hist(sc[k],dc[k],weights*ok[k],8))
def main():
 controls();shifts()
 record('baseline')
 record('joint',joint=True)
 for k in [.05,.1,.14,.15,.20,.50,1,0]:record('glide'+str(k),c=k)
 for k in [0,.5,.75,.9,.95]:record('detection_scale'+str(k),P=pod*k)
 for k in [3,8]:record('swath'+str(k),P=grid['pod_total_r'+str(k)].astype(float))
 record('pre_armada',P=grid['pod_atsb_oi18'].astype(float))
 for k in [.1,.25,.5]:record('unknown_extra'+str(k),P=1-(1-pod)*(1-k*(~grid['has_bathy'])))
 for label,f in [('no_transport',1),('no_wa',wind*barn),('no_wind',wa*barn),('no_barn',wind*wa),('tempered',np.sqrt(L))]:record(label,like=f)
 for width in [1.5,6,12]:record('width'+str(width),b=componentB(width=width))
 for coef in [0,3,12]:record('satellite'+str(coef),b=componentB(coef=coef))
 for floor in [-2500,0,1500]:record('fuel'+str(floor),b=componentB(weights=fuel>=floor))
 record('fuel_soft',b=componentB(weights=ndtr(fuel/2500)))
 fam=np.concatenate([np.load(c+'.npz')['f'].astype(int)+i*100000 for i,c in enumerate(classes)])
 _,ii,count=np.unique(fam,return_inverse=True,return_counts=True)
 assert len(count)==38
 record('equal_parent',b=componentB(weights=1/count[ii]))
 # Contribution by parent to the top two squares and exclusion sensitivity
 weights=normal(np.exp(np.maximum(-6*(chi-chi.min()),-30)))
 A0=np.diff(ndtr((s[:,None]-ss)/3),axis=0)
 B0=np.diff(ndtr((d[:,None]-dd)/3),axis=0)
 groups=[];parts=[]
 for i in range(len(count)):
  m=ii==i;u=(A0[:,m]*weights[m])@B0[:,m].T
  parts.append(u);sh=blocks(u*L*(1-pod))/blocks(B*L*(1-pod)).clip(1e-50)
  reduced=blocks(score(A,np.maximum(B-u,0))[1]);k,l=top(reduced,1)[0]
  groups.append([fam[m][0],count[i],weights[m].sum(),*sh[tuple(ref10.T)],k,l,*center(k,l),reduced.max(),reduced[ri,rj],int((reduced>reduced[ri,rj]).sum()+1)])
 assert np.max(abs(np.sum(parts,axis=0)-B))<1e-12
 save('families','root n weight '+' '.join('share'+str(i+1)for i in range(10))+' i j lat lon peak old_peak old_rank',groups)
 print('dominant roots',np.max(np.array(groups)[:,3:13],axis=0))
 alternative()
 save('comparison','case detection glide lat lon delta_km peak original_rank original_mass original_ten best_ten overlap no_bathy total_variation',results)
 save('ranked','case rank i j lat lon mass',details)
if __name__=='__main__':main()
