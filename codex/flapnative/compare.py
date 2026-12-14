from run import *
def dist(x,y):
 a,b=np.broadcast_arrays(x,y)
 return G.inv(a[...,0],a[...,1],b[...,0],b[...,1])[2]*.001
def output(name,rows):
 with open(name+'.csv','w')as f:
  w=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n');w.writeheader();w.writerows(rows)
def med(x):return round(float(np.median(x)),4)if len(x)else ''
def pct(x):return round(float(np.quantile(x,.95)),4)if len(x)else ''
def measure(n):
 v=np.load(f'forcing{n}.npy')
 names=['coarse','daily','spatial','native']
 rec=[];vote=[]
 for d,day in enumerate([30,90]):
  known=np.array([obs[r['id'],r['day'],day]['valid']=='1'for r in items])
  ready=np.isfinite(v[:,d,0,0,0,0,0])
  if not ready.any():continue
  ans=np.array([[float(obs[r['id'],r['day'],day][c]) for c in ['x','y']] if ok else [np.nan,np.nan] for r,ok in zip(items,known)])
  legal=(v[:,d,...,3]==0)
  good=known&ready&legal[...,0].all((1,2,3))
  xy=v[:,d,...,:2]
  loss=dist(xy,ans[:,None,None,None,None,:])
  for m in range(3):
   common=loss[good,m,:,-1,0]
   for j,tag in enumerate(names):
    paired=dist(xy[good,m,0,-1,0],xy[good,m,j,-1,0])
    dt=dist(xy[good,m,j,-1,0],xy[good,m,j,0,0])
    rec.append(dict(days=day,model=m,grid=tag,ready=ready.sum(),measured=(known&ready).sum(),lost=(known&ready&~legal[:,m,j,-1,0]).sum(),n=good.sum(),median=med(common[:,j]),better=(common[:,j]<common[:,0]).sum(),delta=med(paired),delta95=pct(paired),step95=pct(dt)))
    for a,axis in enumerate(axes):
     s=slice(2*a+1,2*a+3);use=good&legal[...,s].all((1,2,3,4))
     delta=loss[use,m,:,:,s]-loss[use,m,:,:,0:1]
     sc=np.where(abs(delta)<1e-7,.5,(delta>0)*1.)
     vote.append(dict(days=day,model=m,grid=tag,axis=axis['label'],n=use.sum(),score=round(float(sc[:,j,-1].mean()),5)if use.any()else '',differ=(sc[:,j,-1]!=sc[:,0,-1]).any(1).sum(),time=(sc[:,j,0]!=sc[:,j,-1]).any(1).sum()))
 output(f'fleet{n}',rec);output(f'vote{n}',vote)
if __name__=='__main__':
 import sys
 measure(int(sys.argv[1]))
