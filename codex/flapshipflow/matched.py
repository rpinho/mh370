from test import save
import csv, numpy as np
times={r['idx']:r['time'][:13] for r in csv.DictReader(open('../../flapgauge/src/fncm_firstbin.csv'))}
rows=list(csv.DictReader(open('pairs.csv')))
table=[]
for local in ('1','0'):
 d={z:{r['idx']:r for r in rows if r['local']==local and r['depth']==z} for z in ('244.34','484.34','1012.34')}
 ids=sorted(set.intersection(*(set(a) for a in d.values())))
 assert len(ids)>0
 keys='obs_e obs_n model_e model_n deep_e deep_n deepmod_e deepmod_n'.split()
 h=np.array([times[i] for i in ids])
 for z,a in d.items():
  x=np.array([[float(a[i][k]) for k in keys] for i in ids])
  if z=='244.34':base=x[:,:4]
  assert np.array_equal(base,x[:,:4])
  for label,y in [('profile',x),('UTC_hour',np.array([x[h==t].mean(0) for t in sorted(set(h))]))]:
   o,v,b,m=np.split(y,4,axis=1)
   for mode,p,q in [('raw',o,v),('difference',o-b,v-m)]:
    table.append([local,z,label,mode,len(p),p[:,0].mean(),q[:,0].mean(),np.mean(np.linalg.norm(p-q,axis=1)),np.sum(np.sign(p[:,0])==np.sign(q[:,0]))])
save('matched','local depth unit mode n east_obs east_bran mean_vector_error same_sign',table)
