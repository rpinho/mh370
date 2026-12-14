import score as sc
from setup import *
from sensor import extra,path
save=sc.save
src=Path('score.py').read_text().replace("np.save('sufficient.npy'","np.save('sensor_sufficient.npy'")
# Replace only filenames and variant labels, rerun exact scoring code in a separate namespace.
scope=dict(__name__='__main__')
src=src.replace("path=Path('../events'+Path.cwd().name)","from sensor import path,extra as variants").replace("open(file+'.csv'","open('sensor_'+file+'.csv'")
exec(src,scope)
a=scope['a'];b=np.load('sufficient.npy')
for tag in [a,b]:assert tag.shape==(16,2,4,len(sc.terms),2,31)
rng=np.random.default_rng(10321);weights=rng.multinomial(16,np.ones(16)/16,4096)/16
out=[]
for j,current in enumerate(cases):
 for panel in ['original','confirmed','mapped7','no4']:
  for label,y in [('matched',a[:,j,[2,3]]),('all',a[:,j,[0,1]]),('fallback',np.stack((b[:,j,2],a[:,j,0]),axis=1))]:
   p=sc.evaluate(y.mean(0),panel)
   pp=np.concatenate([sc.evaluate(np.tensordot(wt,y,axes=1),panel)@c.ARC_LATS for wt in np.array_split(weights,16)])
   v=p@c.ARC_LATS
   out.append([current,panel,label,*v,v[1]-v[0],*np.quantile(pp[:,1]-pp[:,0],[.025,.975]),np.abs(p[0]-p[1]).sum()/2])
save('sensor_contrast','current panel contrast mean1 mean2 change low high tv',out)
