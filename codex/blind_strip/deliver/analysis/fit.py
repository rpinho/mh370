from features import *
target=np.where(offsets==0)[0][0]
def apply(ds,model):
 return ((ds['features']-model['mean'])/model['scale'])@model['weights']
def score(ds):
 x=ds['features']
 eligible=ds['good'][:,target]&((ds['good']&candidate).sum(axis=1)>=1)
 support=ds['good']&candidate&eligible[:,None]
 weight=support/np.maximum(1,support.sum(1))[:,None]
 weight/=weight.sum()
 q=x[support];wi=weight[support]
 m=wi@q;scale=np.sqrt(wi@((q-m)**2));assert scale.min()>0
 u=(q-m)/scale
 cov=(u*wi[:,None]).T@u
 v=((x[eligible,target]-m)/scale).mean(axis=0)
 w=np.linalg.solve(cov+np.eye(len(m)),v)
 model=dict(mean=m.tolist(),scale=scale.tolist(),weights=w.tolist(),train_blocks=ds['blocks'].tolist(),stations=int(eligible.sum()))
 values=apply(ds,model)
 a=values[support];sort=np.argsort(a)
 model['threshold']=float(a[sort][np.searchsorted(np.cumsum(wi[sort]),.95)])
 model['controls']=int(len(a))
 return model
def diagnostic(ds,model):
 values=apply(ds,model)
 prof=[]
 for j,off in enumerate(offsets):
  good=ds['good'][:,j]&ds['good'][:,target]
  if not good.any():continue
  x=values[good,j]
  prof.append(dict(offset=int(off),n=len(x),jump=float(np.median(abs(ds['brightness'][good,j]))),median=float(np.median(x)),frac=float(np.mean(x>model['threshold']))))
 write('profile',prof)
 # Strongest repeated brightness contrast per kilometre, no test block used.
 out=[]
 for side in [-1,1]:
  for lo in range(1000,8000,1000):
   items=[r for r in prof if lo<=r['offset']*side<lo+1000 and r['n']>=10]
   if items:out.append(max(items,key=lambda r:r['jump']))
 model['nuisance_offsets']=[r['offset'] for r in out]
 write('repeated',out)
def fit():
 ds=get(True);model=score(ds);diagnostic(ds,model)
 Path('frozen.json').write_text(json.dumps(model,indent=2))
 print('TRAIN',model['stations'],model['controls'],model['threshold'],model['weights'],model['nuisance_offsets'])
 print('model',digest(Path('frozen.json').read_bytes()))
if __name__=='__main__':fit()
