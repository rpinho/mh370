import numpy as np
from drift import load,stokes,integrate
from flow import axes,epoch,DAYS,read,save,G
def check():
 a=load('ocean.npz');w,_=stokes()
 picks=[r for r in axes()if r['label']in ['A_SE','C5_C6']]
 starts=[z for z in read('starts.csv')if z['group']=='new'and z['first']=='1']
 ep={(q['id'],q['day']):q for q in read('endpoints.csv')if q['duration']=='90'}
 gen=np.random.default_rng(54851)
 n=256
 data=[];tally=[]
 for day in DAYS:
  d=str(day)
  rows=[q for q in starts if q['day']==d]
  points=np.array([[float(q['x']),float(q['y'])]for q in rows])
  endpoint=np.array([[float(ep[q['id'],d][k]or 'nan')for k in ['x','y']]for q in rows])
  def jitter(p):
   offsets=gen.uniform(-.0005,.0005,size=(len(p),n+1,2));offsets[:,0]=0.
   return p[:,None,:]+offsets
  z=jitter(points);truth=jitter(endpoint)
  p=[z]
  for q in picks:
   for sign in [-1,1]:
    f=np.full(z.shape[:2],q['az']);dist=np.full(z.shape[:2],sign*q['km']*1000)
    p.append(np.stack(G.fwd(z[:,:,0],z[:,:,1],f,dist)[:2],axis=-1))
  r=np.stack(p).reshape(-1,2)
  allmodels=[]
  for model in [0,1,2]:
   y=integrate(a,r,90,start=(day-epoch).days,wave=w,weight=int(model==2),frac=.012*int(model==1))
   y=y.reshape((5,len(rows),n+1,4))
   y[y[:,:,:,3]!=0,:2]=np.nan
   obs=np.broadcast_to(truth,y[:,:,:,:2].shape)
   err=G.inv(y[:,:,:,0],y[:,:,:,1],obs[:,:,:,0],obs[:,:,:,1])[2]
   origin=np.broadcast_to(y[0,:,:1,:2],z.shape)
   gain=G.inv(z[:,:,0],z[:,:,1],np.broadcast_to(z[:,:1,0],z[:,:,0].shape),np.broadcast_to(z[:,:1,1],z[:,:,1].shape))[2]
   delta=G.inv(y[0,:,:,0],y[0,:,:,1],origin[:,:,0],origin[:,:,1])[2]/1000
   assert np.nanmax(gain)<80
   allmodels.append((err,delta))
  for i,q in enumerate(rows):
   for k,axis in enumerate(picks):
    sign=np.array([j[0][[0,2*k+1,2*k+2],i,:]for j in allmodels])
    ok=np.isfinite(sign).all((0,1))
    for m,(e,D)in enumerate(allmodels):
     good=(sign[m,0]<sign[m,1:]).astype(float)
     correct=good.mean(0)
     correct[~ok]=np.nan
     change=good[:,1:]!=good[:,:1]
     vals=D[i,1:];vals=vals[np.isfinite(vals)]
     positions=ok[1:].sum()
     data.append(dict(id=q['id'],date=d,axis=axis['label'],model=m,base=correct[0],valid=positions,mean=np.nanmean(correct[1:])if positions else '',swap=np.mean(change[:,ok[1:]])if ok[0]and positions else '',max_km=max(vals)if len(vals)else ''))
     tally.append((q['id'],axis['label'],m,correct,D[i]))
  print(day,flush=True)
 save('perturb.csv',data)
 out=[]
 for axis in picks:
  for m in [0,1,2]:
   r=[q[3]for q in tally if q[1]==axis['label'] and q[2]==m]
   c=np.stack(r);base=c[np.isfinite(c[:,0])]
   D=np.array([q[4]for q in tally if q[1]==axis['label'] and q[2]==m]);delta=D[np.isfinite(c[:,0]),1:].ravel()
   delta=delta[np.isfinite(delta)]
   ref=next(q for q in read('rank.csv')if q['profile']=='new'and q['h']=='0.25'and q['d']=='90'and q['axis']==axis['label']and int(q['model'])==m)
   assert len(base)==int(ref['valid']) and abs(np.mean(base[:,0])-float(ref['mean']))<1.e-12
   scores=np.nanmean(base[:,1:],axis=0)
   keep=np.isfinite(base[:,1:]).sum(0)
   swap=[q['swap']for q in data if q['axis']==axis['label']and q['model']==m and q['swap']!='']
   out.append(dict(axis=axis['label'],model=m,valid=len(base),nominal=np.mean(base[:,0]),min_valid=min(keep),mean=np.mean(scores),p05=np.quantile(scores,.05),p95=np.quantile(scores,.95),flip=np.mean(swap),median_km=np.median(delta),p95_km=np.quantile(delta,.95),max_km=max(delta)))
 save('jitter.csv',out)
if __name__=='__main__':check()
