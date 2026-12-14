from track import *
def norm(x):return np.linalg.norm(x,axis=-1)
def aggregate(ids,vals):
 return np.array([np.mean(vals[ids==k],axis=0)for k in sorted(set(ids))])
def sample_metrics(sub,name,variant):
 obs=np.array([[r['ex'],r['ny']]for r in sub])
 pred=np.array([[r['wet_x'],r['wet_y']]for r in sub])
 # NOTE raw wet cell coordinates are separately stored as node_*
 alt=np.array([[r[name+'_x'],r[name+'_y']]for r in sub])
 ok=np.isfinite(alt).all(axis=1)
 ids=np.array([v['id']for v in sub])[ok]
 dx=(pred-obs)[ok];dy=(alt-obs)[ok]
 a=norm(dx);b=norm(dy)
 R=np.c_[a,b,a*a,b*b,dx,dy,(a<b)]
 z=aggregate(ids,R)
 out=[]
 rng=np.random.default_rng(301205)
 idx=rng.integers(0,len(z),size=(5000,len(z)))
 res=(z[:,0]-z[:,1])[idx].mean(1)
 for source,V in [('id',z),('fix',R)]:
  mean=V.mean(0)
  d=mean[0]-mean[1]
  lo,hi=np.quantile(res,[.025,.975])if source=='id' else (np.nan,np.nan)
  out.append(dict(group=variant,baseline=name,unit=source,N=len(a),nID=len(z),kmwet=mean[0],kmbase=mean[1],change=d,low=lo,high=hi,rmsewet=mean[2]**.5,rmsebase=mean[3]**.5,eastwet=mean[4],northwet=mean[5],eastbase=mean[6],northbase=mean[7],fraction_better=mean[8],ids_better=int((z[:,0]<z[:,1]).sum())))
 return out
def date_null(samples,currents,key,seed):
 # Retain every time, wet location and month, circularly shifting dates jointly by a month-specific nonzero offset.
 rng=np.random.default_rng(seed);offsets={};ID=np.array([v['id']for v in samples])
 errors=[]
 for v,c in zip(samples,currents):
  k=v['day']-1
  assert np.allclose(c[k],[v['wet_x'],v['wet_y']])
  if v['month'] not in offsets:offsets[v['month']]=rng.integers(1,len(c),size=5000)
  ix=(k+np.r_[0,offsets[v['month']]])%len(c)
  errors.append(norm(c[ix]-np.array([v['ex'],v['ny']])))
 out=[]
 for mode,A in [('id',aggregate(ID,np.array(errors))),('fix',np.array(errors))]:
  a=A.mean(0);q=a[1:]
  out.append(dict(group=key,unit=mode,nID=len(set(ID)),N=len(ID),real=a[0],mean=q.mean(),lo=np.quantile(q,.025),hi=np.quantile(q,.975),fraction_no_worse=np.mean(q<=a[0]),n_shifts=len(q)))
 return out
def go():
 rows,C=run()
 I=[i for i,v in enumerate(rows)if v['native']=='dry'];J=[i for i,v in enumerate(rows)if v['native']=='wet']
 groups={'dry':I,'wet25':J}
 for key,f in [('dry1',lambda z:z['shore']>1),('dry2',lambda z:z['shore']>2),('dry5',lambda z:z['shore']>5),('endsea',lambda z:not z['land_next']),('lost',lambda z:z['lost']=='lost'),('attached',lambda z:z['lost']=='attached'),('early',lambda z:z['era']=='2020'),('late',lambda z:z['era']=='2023'),('no37',lambda z:z['id']!='300234063998880')]:
  groups[key]=[i for i in I if f(rows[i])]
 groups['degree']=[j for j,v in enumerate(rows)if v['dry_deg']]
 groups['first']=[next(i for i in I if rows[i]['id']==k)for k in sorted(set(rows[i]['id']for i in I))]
 results=[];scrambles=[];drifters=[]
 for key,indices in groups.items():
  if not indices:continue
  sub=[rows[i]for i in indices]
  for name in ['zero','prev','four','inter','clim','shift-14','shift-7','shift7','shift14']:
   if not any(np.isfinite(v[name+'_x'])for v in sub):continue
   results.extend(sample_metrics(sub,name,key))
  scrambles.extend(date_null(sub,[C[i]for i in indices],key,80917))
 for k in sorted({rows[i]['id']for i in I}):
  sub=[rows[i]for i in I if rows[i]['id']==k]
  drifters.append(dict(id=k,first=sub[0]['time'],last=sub[-1]['time'],status=sub[0]['lost'],N=len(sub),wet=sample_metrics(sub,'zero','')[0]['kmwet'],zero=sample_metrics(sub,'zero','')[0]['kmbase'],prev=sample_metrics(sub,'prev','')[0]['kmbase']))
 save('drifters',drifters);save('summary',results);save('shifts',scrambles)
if __name__=='__main__':go()
