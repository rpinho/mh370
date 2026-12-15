from compare import *
from scipy.sparse.csgraph import connected_components
def stress():
 obs=readobs();ix=np.array([i for i,r in enumerate(data)if r['group']=='new'])
 p=obs[ix]
 delta=np.min(km(p[:,None],p[None,:]),axis=-1)
 base=np.array([float(r['hycom'])-float(r['bran'])for r in rows('paired')if r['h']=='360' and r['group']=='new'])
 assert base.shape==(12,)
 out=[]
 for dist in (150,300,500,1000):
  c,g=connected_components(delta<dist,directed=False)
  m=[np.mean(base[g==i])for i in range(c)]
  out.append(dict(cut=dist,groups=c,mean_min=round(min(m),4),median=round(np.median(m),4),wins=sum(v>0 for v in m),ids=' '.join(str(j)for j in g)))
 save('regions',out)
 def traj(ax,v,o,offset=0):
  flow=RGI(ax,v)
  z=o[0].copy();out=[]
  def velocity(t,q):
   return flow([[np.clip(t+offset,ax[0][0],ax[0][-1]),q[1],q[0]]])[0]
  def step(p,w,h):
   return np.array(G.fwd(*p,np.rad2deg(np.arctan2(*w)),h*3600*np.linalg.norm(w))[:2])
  for i in range(720):
   t=i*.5;mid=step(z,velocity(t,z),.25)
   z=step(z,velocity(t+.25,mid),.5)
   if (i+1)%12==0:out.append(z)
  return km(np.array(out),o[1:])
 bc=getbran();res=[]
 for i in ix:
  r=data[i];o=obs[i];ax,v=hy(r)
  values=[traj(*bc,o),traj(ax,v,o),traj((np.arange(121)*3,*ax[1:]),v,o),traj(*bc,o,-12),traj(*bc,o,12)]
  for q,k in enumerate(['bran','hycom']):
   s=next(u for u in rows(k)if u['id']==r['id']and u['h']=='360')
   assert abs(values[q][-1]-float(s['miss']))<.7
  for j,vv in enumerate(np.array(values).T):
   res.append(dict(id=r['id'],hours=(j+1)*6,**dict(zip('bran hycom bad_clock early late'.split(),np.round(vv,6)))))
 save('stress',res)
 a=np.array([[r[k] for k in ['bran','hycom','bad_clock','early','late']]for r in res]).reshape(12,60,5)
 for i in [39,43,47,51,55,58,59,'avg']:
  u=a[:,3::4].mean(1)if i=='avg'else a[:,i]
  print(i,'wins',np.sum(u[:,0]<u[:,1]),'median',np.median(u[:,1]-u[:,0]),'badtime',np.sum(u[:,0]<u[:,2]),'early/late',np.sum(u[:,3:]<u[:,1:2],axis=0))
if __name__=='__main__':stress()
