from official import *
from pathlib import Path
# Load the same control definitions without running all historical panels.
exec(Path('evidence.py').read_text().split('\nout=[]')[0])
P=Path('../shore'+Path.cwd().name)
keys=[(a,r)for a in ['proxy','ga','high']for r in [999,25,10,50]]
hashes=[];files=[];hits=[]
for seed in range(16):
 for l,target in [('event',files),('hit',hits)]:
  f=P/f'{l}{seed}.npy';hashes.append([f.name,hashlib.sha256(f.read_bytes()).hexdigest()]);target.append(np.load(f,mmap_mode='r'))
save('shorehashes','file sha256',hashes)
stats=[];score=[];results=[];controls=[]
prev={(r['model'],r['launch'],r['block'],r['panel']):float(r['mean'])for r in csv.DictReader(open('arcresult.csv'))}
for t,model in enumerate(cases):
 for j,(axis,cut)in enumerate(keys):
  data=np.array([v[t,j] for v in files]);dist=np.array([v[t,j,...,0]for v in hits])
  code=data[...,0];keep=(code>=0)&(code<7)
  assert np.array_equal(keep,dist!=999)
  if cut==999:base=data.copy()
  else:
   # If the old capture passed this distance gate, the entire outcome is unchanged.
   mask=(olddist<=cut)
   assert np.array_equal(data[mask],base[mask])
  if cut==999:olddist=dist.copy()
  for r,name in enumerate([*c.REGION_NAMES,'total']):
   mask=(code==r)if r<7 else keep
   km=dist[mask]
   stats.append([model,axis,cut,name,len(km),*(np.sum(km>x)for x in [10,25,50,100]),np.sum(km< -25),*np.quantile(km,[.1,.5,.9]),np.mean((code!=base[...,0])|(data[...,1]!=base[...,1]))])
  for label,block in [('all',data),('first',data[:8]),('second',data[8:])]:
   k=make(block[:,None])
   for panel in ['ten_mix','three_mix','early_mix','original']:
    obs=catalog[panel];p=i.compute_posterior(k,obs).posterior
    if cut==999 and axis!='ga':assert abs(p@c.ARC_LATS-prev[model,axis,label,panel])<1e-8
    if cut==999:results.append((label,panel,p))
    old=next(v for b,q,v in results[-12:]if label==b and panel==q)
    score.append([model,axis,cut,label,panel,*summary(p),(p-old)@c.ARC_LATS,np.sum(abs(p-old))/2])
   if label!='all':continue
   tab=calibrated(k)
   for name in ['three_mix','ten_mix']:
    rng=np.random.default_rng(49115)
    obs=catalog[name];realval=real(obs,tab)
    inj,ctrl=draw(obs,tab);thresh=np.quantile(ctrl,.95)
    controls.append([model,axis,cut,name,np.exp(realval[0]),len(realval),np.mean(realval>=realval[0]),len(ctrl),np.mean(ctrl>=realval[0]),np.mean(inj>=thresh),np.median(inj),np.median(ctrl)])
  print(model,axis,cut,int(keep.sum()),flush=True)
save('shoreevents','model axis cut region total gt10 gt25 gt50 gt100 inland25 p10 median p90 any_change_fraction',stats)
save('shoreeffect','model axis cut block panel mean mode log10_345_vs_38 mass345_36 shift tv',score)
save('shorecontrol','model axis cut panel ratio orders perm_ge simulations separate_ge recovery median_log_common median_log_separate',controls)
