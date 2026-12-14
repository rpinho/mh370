from run import *
traj=np.load('traj.npy')
def dist(x,y):
 a,b=np.broadcast_arrays(x,y)
 return G.inv(a[...,0],a[...,1],b[...,0],b[...,1])[2]*.001
def write(f,arr):
 with open(f+'.csv','w')as fp:
  w=csv.DictWriter(fp,fieldnames=arr[0].keys(),lineterminator='\n')
  w.writeheader();w.writerows(arr)
def getxy(q):
 if q['valid']=='0':return [np.nan,np.nan]
 return [float(q[j])for j in ['x','y']]
def out(y):return round(float(y),6)
def med(x):return out(np.median(x)) if len(x) else ''
def mx(x):return out(np.max(x))if len(x) else ''
def avg(x):return out(np.mean(x))if len(x)else ''
def vote(gap):return np.where(abs(gap)<1e-7,.5,(gap>0).astype(float))
target=np.array([[getxy(obs[r['id'],r['day'],n])for n in [30,90]]for r in items])
xy=traj[...,:2];valid=traj[...,3]==0
loss=dist(xy,target[:,:,None,None,None])
ref=dist(xy,xy[:,:,:,-1:,:,:])
records=[];rows=[];cases=[]
fine=[3,4,7,8]
for d,days in enumerate([30,90]):
 known=np.isfinite(target[:,d,0])
 good=known&valid[:,d,:,:,0].all((1,2))
 for m in range(3):
  for j,(method,step) in enumerate(schemes):
   delta=ref[good,d,m,j,0]
   rows.append(dict(days=days,model=m,method=method,hours=24/step,known=known.sum(),stopped=(known&~valid[:,d,m,j,0]).sum(),common=good.sum(),err_med=med(loss[good,d,m,j,0]),delta_med=med(delta),delta_max=mx(delta),gt120=(delta>119.8666298).sum()))
 for k,ax in enumerate(axes):
  sl=slice(k*2+1,k*2+3)
  mask=good&valid[:,d,:,:,sl].all((1,2,3))
  for m in range(3):
   gap=loss[mask,d,m,:,sl]-loss[mask,d,m,:,0:1]
   v=vote(gap)
   assert np.all(v+vote(-gap)==1)
   spread=v[:,fine,:]
   mn=spread.min(1);ma=spread.max(1)
   for i,z in enumerate(np.flatnonzero(mask)):
    cases.append(dict(days=days,axis=ax['label'],model=m,id=items[z]['id'],mid6=avg(v[i,0]),rkfinal=avg(v[i,-1]),minFine=avg(mn[i]),maxFine=avg(ma[i]),changed=int((v[i,0]!=v[i,-1]).any())))
   for j,(method,step) in enumerate(schemes):
    records.append(dict(days=days,axis=ax['label'],model=m,method=method,hours=24/step,n=mask.sum(),win=avg(v[:,j]),flips=((v[:,j]!=v[:,-1]).any(1)).sum(),minFine=avg(mn),maxFine=avg(ma),uncertain=(mn!=ma).any(1).sum()))
write('scores',records);write('cases',cases);write('stability',rows)
if __name__=='__main__':
 for row in rows:
  if row['days']==90 and row['hours'] in [6,0.375]:print(row)
 for rec in records:
  if rec['axis']=='A_SE' and rec['days']==90 and rec['hours'] in [6,.375]:print(rec)
