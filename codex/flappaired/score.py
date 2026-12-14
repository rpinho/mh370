from setup import *
from scipy.special import softmax
from itertools import product
from dataclasses import replace
from datetime import date
def save(file,header,table):
 with open(file+'.csv','w')as q:
  w=csv.writer(q,lineterminator='\n');w.writerow(header.split());w.writerows(table)
path=Path('../events'+Path.cwd().name)
obs=c.get_real_debris_catalog('primary')
assert [d.item_id for d in obs]==['D%02d'%i for i in range(1,11)]
def edit(j,t):
 return replace(obs[j-1],dt_days=(date.fromisoformat(t)-date(2014,3,8)).days,date_str=t)
confirmed=[obs[0],obs[5],edit(8,'2016-06-20')]
seven=confirmed+[obs[1],edit(3,'2016-02-27'),edit(4,'2016-03-22'),obs[4]]
panels={'original':obs,'confirmed':confirmed,'mapped7':seven,'no4':[q for q in seven if q.item_id!='D04']}
for cls in ['low','moderate']:
 panels['all_'+cls]=[seven[0]]+[replace(q,leeway_class=cls)for q in seven[1:]]
groups={key:i.debris_items_to_observations(items)for key,items in panels.items()}
terms=sorted({u for group in groups.values()for u in group})
def summary(p):
 return np.array([p@c.ARC_LATS,c.ARC_LATS[p.argmax()],np.log10(p[19]/p[26]),p[19:23].sum()])
def reduce(kernel):
 rows=[]
 for r,t,k in terms:
  pr=kernel.probs_by_class[k]
  rows.append(np.stack([pr[:,r,t],pr.sum((1,2))],axis=0))
 return np.array(rows)
def evaluate(a,label):
 ix=[terms.index(q)for q in groups[label]]
 b=a[...,ix,:,:]
 assert np.all(b[...,1,:]>0)
 ll=np.log(.92*b[...,0,:]/b[...,1,:]+.08/1540+1e-12).sum(-2)
 return softmax(ll,axis=-1)
def kernel(z):
 h={}
 for k,name in enumerate(kinds):
  code,day=z[k,:,:,:2].transpose(2,0,1)
  ok=(code>=0)&(code<7)
  counts=np.zeros((31,7,220));np.add.at(counts,(np.nonzero(ok)[0],code[ok],day[ok]//5),1)
  assert counts.sum()==ok.sum()
  h[name]=gaussian_filter1d(counts/500.,3,axis=-1,mode='nearest')
 return i.apply_beaching_delay_to_kernel(i.ForwardKernel('pair',h,{}))
def load():
 table=[];diag=[];hashes=[]
 for seed in range(16):
  p=path/f'seed{seed}.npy';a=np.load(p)
  assert a.shape==(2,4,3,31,500,4)
  hashes.append([p.name,hashlib.sha256(p.read_bytes()).hexdigest()])
  parts=[]
  for j,l in product(range(2),range(4)):
   z=a[j,l]
   k=kernel(z);v=reduce(k)
   for name,g in groups.items():
    assert np.max(abs(evaluate(v,name)-i.compute_posterior(k,g).posterior))<1e-12
   base=a[j,0]
   diag.append([seed,cases[j],list(variants)[l],z[...,0].size,(z[...,0]==-1).sum(),(z[...,0]==7).sum(),(z[...,0]!=base[...,0]).sum(),z[...,3].sum(),(z[...,3]>0).sum()])
   parts.append(v)
  table.append(parts)
 save('diagnostics','batch currents wind n uncaptured exits changed_region missing_days missing_particles',diag)
 save('eventfiles','file sha256',hashes)
 a=np.array(table).reshape(16,2,4,len(terms),2,31)
 np.save('sufficient.npy',a)
 return a
if __name__=='__main__':
 a=load();rng=np.random.default_rng(306150)
 weights=rng.multinomial(16,np.ones(16)/16,4096)/16
 out=[];sensitivity=[]
 for j,current in enumerate(cases):
  for name in groups:
   for tag,block in [('first',a[:8]),('second',a[8:]),('all',a)]:
    p=evaluate(block[:,j].mean(0),name)
    for l,wind in enumerate(variants):
     out.append([current,name,tag,wind,*summary(p[l]),summary(p[l])[0]-summary(p[0])[0],abs(p[l]-p[0]).sum()/2])
   if name not in ['original','confirmed','mapped7','no4']:continue
   pp=[];tv=[]
   for w in np.array_split(weights,32):
    m1=evaluate(np.tensordot(w,a[:,j],axes=1),name)
    pp.append(m1@c.ARC_LATS);tv.append(np.sum(abs(m1-m1[:,:1]),axis=-1)/2)
   y=np.vstack(pp);tv=np.vstack(tv)
   for l,wind in enumerate(variants):
    d=y[:,l]-y[:,0]
    sensitivity.append([current,name,wind,*np.quantile(d,[.025,.5,.975]),*np.quantile(tv[:,l],[.025,.5,.975])])
 save('summary','current panel block wind mean mode log10_345_vs_38 mass345_36 shift tv',out)
 save('uncertainty','current panel wind low median high tvlow tvmedian tvhigh',sensitivity)
