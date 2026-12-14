from score import *
from collections import defaultdict
from itertools import product
reg={int(r['item']):r for r in csv.DictReader(open('../../flapregistry/src/registry.csv'))}
assert len(reg)==32
best=[n for n,r in reg.items()if r['category'] in ['confirmed','almost certain']]
secure=[n for n,r in reg.items()if r['category']=='confirmed']
assert best==[1,2,3,4,5,6,10,16,19,22] and secure==[1,10,19]
assert all(reg[n]['drift_model_in_attribution']=='not seen in text'for n in best)
names=dict(zip(['Réunion','Mozambique','South Africa','Rodrigues','Mauritius','Madagascar','Tanzania'],[0,4,6,2,1,3,5]))
def panel(ids,cl='mix',early=False):
 out=[]
 for n in ids:
  r=reg[n];d=int(r['evidence_days'if early else 'nominal_days'])
  assert d==(date.fromisoformat(r['earliest_documented_day_if_daily'if early else 'nominal_find'])-date(2014,3,8)).days
  out.append((names[r['region']],d//5,'high_flaperon'if n==1 else cl))
 return out
assert panel(secure,'moderate')==groups['confirmed']
for n,dd in [(10,[792,794]),(19,[835,836,838])]:assert {d//5 for d in dd}=={int(reg[n]['nominal_days'])//5}
catalog={'original':groups['original'],'dropD10':groups['original'][:-1]}
for tag,ids in [('three',secure),('ten',best),('early',best),('no4',[n for n in best if n!=4])]:
 for cl in ['mix','low','moderate']:
  catalog[tag+'_'+cl]=panel(ids,cl,tag=='early')
for u,v in product(kinds,kinds):
 catalog['three_'+u+'_'+v]=[panel([1])[0],panel([10],u)[0],panel([19],v)[0]]
for r in range(7):catalog['drop_'+str(r)]=[a for a in panel(best)if a[0]!=r]
def make(z):
 h={}
 for j,kind in enumerate(kinds):
  code,day=z[:,:,j,:,:,:2].transpose(4,2,0,1,3).reshape(2,31,-1)
  assert len(code)==31
  ok=(code>=0)&(code<7)
  v=np.zeros((31,7,220))
  np.add.at(v,(np.nonzero(ok)[0],code[ok],day[ok]//5),1)
  assert v.sum()==ok.sum()
  h[kind]=gaussian_filter1d(v/code.shape[1],3,axis=-1,mode='nearest')
 h['mix']=(h['low']+h['moderate'])/2
 k=i.apply_beaching_delay_to_kernel(i.ForwardKernel('model',h,{}))
 return k
def allk():
 for prefix,keys in [('events',list(variants)),('sense',['dry_fill','w_all','ma','mw'])]:
  source=Path('../'+prefix+'src')
  check='eventfiles.csv' if prefix=='events' else 'sensor_eventfiles.csv'
  ff=list(csv.DictReader(open(check)))
  assert len(ff)==16
  z=[]
  for r in ff:
   p=source/r['file'];assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256']
   z.append(np.load(p))
  z=np.array(z)
  for j,model in enumerate(cases):
   for t,wind in enumerate(keys):
    yield model,wind,make(z[:,:,t][:,j:j+1])
if __name__=='__main__':
 table=[];post=[];allmaps={}
 verify={(r['current'],r['wind']):r for path in ['summary.csv','sensor_summary.csv']for r in csv.DictReader(open(path))if r['panel']=='original'and r['block']=='all'}
 for model,wind,k in allk():
  for name,obs in catalog.items():
   ans=i.compute_posterior(k,obs)
   p=ans.posterior
   if name=='original':assert abs(ans.mean_lat-float(verify[model,wind]['mean']))<1e-9
   if wind=='baseline':allmaps[model,name]=p
   base=allmaps[model,name]
   order=np.argsort(-p);nn=np.searchsorted(p[order].cumsum(),.9)+1
   table.append([model,wind,name,len(obs),*summary(p),int(nn),np.max(p),ans.mean_lat-base@c.ARC_LATS,abs(p-base).sum()/2])
   post.append([model,wind,name,*p])
 save('registryresults','model wind panel n mean mode log10_345_vs_38 mass345_36 bins90 peak shift tv',table)
 save('registrypost','model wind panel '+' '.join(map(str,c.ARC_LATS)),post)
