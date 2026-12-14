from setup import *
from concurrent.futures import ThreadPoolExecutor
import time
satdata=np.load('../../flapwindobs/src/windsat201405.npz')
def project(prefix):
 u=np.stack([satdata[prefix+t]for t in 'uv'],axis=-1)
 # A complex mask can export NaN + 0j. Treat vectors atomically.
 count=satdata['matched_days' if prefix else 'days']
 u[~np.isfinite(u).all(-1)]=np.nan
 assert np.array_equal(np.isfinite(u[...,0]),count>=16)
 assert np.array_equal(np.isnan(u[...,0]),np.isnan(u[...,1]))
 assert u.shape==(248,460,2) and np.nanmax(abs(u))<40
 return RegularGridInterpolator((satdata['lat'],satdata['lon']),u,bounds_error=False,fill_value=np.nan)((y,x))
ma=project('matched_ascat_');mw=project('matched_windsat_');w=project('')
assert np.array_equal(np.isfinite(ma),np.isfinite(mw))
def merge(a,b):return np.where(np.isfinite(a),a,b)
back=merge(dry,pool[4][2])
extra={'dry_fill':grids(changed(back)),'w_all':grids(changed(merge(w,back))),'ma':grids(changed(merge(ma,back))),'mw':grids(changed(merge(mw,back)))}
guard=grids(changed(ma))
guard2=grids(changed(w))
path=Path('../sense'+Path.cwd().name);path.mkdir(exist_ok=True)
def job(q):
 seed,k,j=q
 a,d=prepare(64101+seed,k,j,500)
 z=[];counts=[]
 for which in [0,1]:
  z.append([run(g,which,a,d)[:,4:]for g in extra.values()])
  # Exposure bracket on original missing-month paths via zero vector at supported positions, NaN otherwise.
  counts.append([run(g,which,a,d[:85])[:,7] for g in footprint])
 b=np.array(z);assert np.array_equal(b,b.astype('i2'))
 return b.astype('i2'),np.array(counts).astype(int)
footprint=[grids(changed(np.where(np.isfinite(g),0,np.nan)))for g in (ma,w,dry)]
if __name__=='__main__':
 start=time.time();rows=[]
 with ThreadPoolExecutor(7)as ex:
  for seed in range(16):
   zz,cc=zip(*ex.map(job,[(seed,k,j)for k in range(3) for j in range(31)]))
   ev=np.array(zz).reshape(3,31,2,4,500,4).transpose(2,3,0,1,4,5)
   cov=31-np.array(cc).reshape(3,31,2,3,500).transpose(2,3,0,1,4)
   for j in range(2):
    for k,src in enumerate(['paired','windSat','dry']):
     val=cov[j,k]
     rows.append([seed,cases[j],src,val.size,(val>0).sum(),(val>=16).sum(),val.sum(),val.size*31])
   p=path/f'seed{seed}.npy';np.save(p,ev);print(seed,hashlib.sha256(p.read_bytes()).hexdigest(),round(time.time()-start,1),flush=True)
 with open('exposure.csv','w')as f:
  wr=csv.writer(f,lineterminator='\n');wr.writerow('seed model source n any half steps total'.split());wr.writerows(rows)
