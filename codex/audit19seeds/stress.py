from recheck import *
from scipy.linalg import eigh_tridiagonal
from itertools import product
def beta_rule(a,b,n):
 # Normalized Jacobi rule for p ~ Beta(a,b), avoiding the large beta normalization.
 t=a+b;d=np.empty(n);e=np.empty(n-1)
 d[0]=(a-b)/t;e[0]=2*np.sqrt(a*b/(1+t))/t
 i=np.arange(1,n);q=2*i+t-2
 d[1:]=(a-b)*(t-2)/(q*(q+2))
 i=i[1:];q=q[1:]
 e[1:]=np.sqrt(4*i*(i+a-1)*(i+b-1)*(i+t-2)/((q*q-1)*q*q))
 nodes,v=eigh_tridiagonal(d,e)
 p=(nodes+1)*.5;w=v[0]**2
 assert abs(p@w-a/t)<1e-12 and abs((p*p)@w-a*(a+1)/(t*(t+1)))<1.e-12
 return p,w
def waquad(f,n):
 x,w=np.polynomial.hermite.hermgauss(n);w/=np.sqrt(np.pi)
 scale=np.exp(.97*np.sqrt(2)*x)
 rates=np.array([0.,.15,.5,1.,2.,6.7])
 with np.load(f) as a:
  m=1 if a['item_type']=='flaperon' else 9
  vals=[]
  for nw,no,cc in zip(a['n_wa_by_lat'],a['n_wio_by_lat'],a['wa_subregion_counts']):
   r=cc@[.25,.8,2.5,.7]/nw if nw else 1.
   p,wt=beta_rule(nw+.5,no+.5,n)
   odds=(p/(1-p))[:,None,None]*r*scale[None,:,None]*rates[None,None,:]
   vals.append(np.einsum('a,abc->bc',wt,(1+odds)**(-m)))
 return np.array(vals),w,rates
def trials(wind,n):
 files=sorted(f for f in Path('runs').glob(f'{wind}_0.012_*.npz') if int(f.stem.split('_')[-1])<20150000)
 assert len(files)==29
 data=[]
 for f in files:
  v,w,rates=waquad(f,n)
  k,obs=derived(f)
  data.append((k,obs,v))
 result={}
 for (kf,flap,f),(kb,pan,b) in product(data[:25],data[25:]):
  # Conditional independence for counts. Vary correlation of detection multipliers only.
  for method,lik in [('independent',(w@f)*(w@b)),('shared',w@(f*b))]:
   assert np.max(np.abs(lik[:,0]-1))<1.e-12
   for label in ['original10','registry10','photo10']:
    base=flap[label][0]+pan[label][0]+flap[14]
    ll=base[:,None]+np.log(lik)
    scores=(logsumexp(ll[19:22],axis=0)-logsumexp(ll[24:27],axis=0))/np.log(10)
    for rate,score,mode in zip(rates,scores,-lat[np.argmax(ll,axis=0)]):
     result[(label,*kf,kb[0],method,rate)]=(score,mode)
 return result
def run():
 out=[];detail=[]
 for wind in ('ncep','metopa'):
  low=trials(wind,24);high=trials(wind,48)
  change=max(abs(v[0]-low[k][0]) for k,v in high.items())
  print(wind,'order 24 vs 48 largest log10 band change',change)
  agg=defaultdict(list)
  for k,(score,mode) in high.items():
   label,w,l,p,method,rate=k
   detail.append(dict(wind=wind,catalog=label,flap=w,angle=l,panel=p,method=method,effort_scale=rate,band=score,mode_s=mode,order_difference=score-low[k][0]))
   agg[label,method,rate].append((score,mode))
  for (cat,m,r),rows in agg.items():
   b,g=np.array(rows).T
   out.append(dict(wind=wind,catalog=cat,method=m,effort_scale=r,wins=sum(b>0),median=np.median(b),min=b.min(),max=b.max(),modes_in_A=sum((g>=34.5)&(g<=35.5))))
 write('effort.csv',out);write('effort_detail.csv',detail)
def reps():
 rows=[]
 for wind,i in product(['ncep','metopa'],range(5)):
  files=[Path('runs')/f'{wind}_0.012_{20140308+j*17+10000*i}.npz' for j in (21,28,29)]
  if not all(f.exists() for f in files):continue
  k,a=derived(files[0]);assert k==(2.5,-25.)
  for f in files[1:]:
   (w,_),b=derived(f)
   for c in ['original10','registry10','photo10']:
    v=a[c][0]+b[c][0]+a[14]+a[c][1]+b[c][1]
    rows.append(dict(wind=wind,index=i,panel=w,catalog=c,**metrics(v)))
 write('repeats.csv',rows)
