from pathlib import Path
import sys
sys.path.insert(0,'../../markstriptest/src')
import score as sc
from score import g,r,write,np
b=np.load('times.npz')
B=b['grids']
avg=np.average(B,axis=1,weights=b['weights'])
flights={'optimized':g.B,'short':sc.B['short'],'long':sc.B['long']}
for k,t in enumerate(range(45,91,5)):
 flights[str(t)]=avg[k]
 for j in range(3):flights[f'{t}_{j}']=B[k,j]
assert np.allclose(flights['short'],avg[:7].mean(0),rtol=0,atol=1e-14)
slope,vis,strip,outline,near=np.load('../../markalltiles/src/terrain.npy').astype(float)
def pod(q,maxp,mid,soft):return q*maxp/(1+np.exp((np.nan_to_num(slope)-mid)/soft))
a=pod(vis,.9,15,3.5);c=pod(near,.90,18,4)
masks={'source':1-g.pod,'none':np.ones_like(g.pod)}
for tag,cover in [('strip',strip),('outline',outline)]:
 d=pod(cover,.85,18,4)
 masks[tag]=((1-a)*(1-d)*(1-c)).mean(2)
 masks[tag+'_no_recent']=((1-a)*(1-d)).mean(2)
 masks[tag+'_linked']=1-np.maximum(np.maximum(a,d),c).mean(2)
def root(da,db):
 return da/(da-db) if da*db<0 else None
rng=np.random.default_rng(119)
for t in rng.uniform(.001,.999,4096):
 d,e=rng.uniform(.01,.99)*np.array([t,t-1])
 assert abs(root(d,e)-t)<1e-13 and root(d,-e)==None
 assert np.sign((1-t+1e-9)*d+(t-1e-9)*e)!=np.sign((1-t-1e-9)*d+(t+1e-9)*e)
rows=[]
for rad in (50,100,150):
 A=sc.dist[2]<=rad;B1=sc.dist[3]<=rad
 assert not (A&B1).any()
 mm=np.array(list(masks.values()))
 M=np.stack([mm,mm*A,mm*B1],axis=1).reshape(-1,A.size)
 for label,L in [('all',g.L),('none',np.ones_like(g.L)),('no_beach',g.wind*g.barn),('no_wind',g.wa*g.barn),('no_barnacle',g.wa*g.wind)]:
  fx=np.array([g.normal(x*L).ravel() for x in [g.A,*flights.values()]])
  coeff=(fx@M.T).reshape(len(fx),len(masks),3)
  for j,key in enumerate(masks):
   z=coeff[0,j];da=z[1]-z[2]
   for name,w in zip(flights,coeff[1:,j]):
    db=w[1]-w[2]
    q=root(da,db)
    pair=lambda u: ((1-u)*z+u*w)
    if q is not None:assert abs(pair(q)[1]-pair(q)[2])<1e-13
    y=pair(.25);p=pair(.5)
    rows.append([rad,label,key,name,q,da,db,y[1]/y[0],y[2]/y[0],p[1]/p[0],p[2]/p[0]])
    if label=='all' and rad==100 and name=='short':
     post=g.score(g.A,flights[name],P=1-masks[key])[1]
     assert abs(post[A].sum()-y[1]/y[0])<1e-10 and abs(post[B1].sum()-y[2]/y[0])<1e-10
     print(key,round(y[1]/y[0],5),round(y[2]/y[0],5),q)
     if key=='strip':assert abs(y[1]/y[0]-.24153331225765898)<1e-8
write('regions','radius drift mask flight equal_at diffA diffB south25 north25 south50 north50',rows)
