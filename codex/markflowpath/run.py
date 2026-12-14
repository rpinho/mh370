from flight import *
from concurrent.futures import ProcessPoolExecutor
seeds=np.unique(raw['seed'])
cases={'warm':{},'cold':dict(warm=False),'late':dict(Tend=75),'straight':dict(turn=False),'R1':dict(prod='R1'),'bias':{},'linear':dict(shape=1),'fast':dict(gain=10),'slow':dict(gain=10,slow=20),'slower':dict(gain=15,slow=30,Tend=75)}
N=4096
def one(q):
 tag,k=q
 batch=draw(k,N,bias=tag=='bias')
 r=fly(batch,**cases[tag])
 a,b,p,d,ld,_,_,_,rec=batch
 m=dict(p=np.column_stack([p,rec,ld,d]),arc7_lat=a,arc7_lon=b)
 o=endpoint(m,1,'R2',32)
 return tag,k,r,o
def stats():
 q=[];checks=[];merged={}
 def record(z,tag):
  f=fine(*z,G.normal(np.ones(z.shape[1])))
  R.record(tag,b=f)
  loc=R.wgs.inv(G.x.ravel(),G.y.ravel(),np.full(G.x.size,R.x0),np.full(G.x.size,R.y0))[2].reshape(G.x.shape)<100000
  s=G.score(G.A,f)[1]
  checks.append([tag,z.shape[1],f.sum(),s[loc].sum(),G.normal(f)[loc].sum()])
  if tag.endswith('normal40') and tag.startswith('all'):R.record(tag+'_noP',b=f,P=0*G.pod)
 with ProcessPoolExecutor(3)as pool:
  for tag,k,r,o in pool.map(one,[(tag,int(k))for tag in cases for k in seeds]):
   old=R.wgs.inv(o[1],o[0],r[1],r[0])[2]/1000
   tests=filters(r)
   mask=tests['normal40']
   q.append([tag,k,len(old),*[m.sum()for m in tests.values()],np.median(r[2]),np.mean((r[2]>=180)&(r[2]<=260)),np.median(r[12]),np.median(old),np.percentile(old,95),r[3].max(),r[4].max()])
   merged.setdefault(tag,[]).append((r,o))
   if tag=='warm':
    record(r[:2,mask],str(k)+'_warm')
    record(o,str(k)+'_jump')
 for tag,values in merged.items():
  r,o=[np.hstack(v)for v in zip(*values)]
  if tag=='warm':record(o,'all_jump')
  for key,mask in filters(r).items():
   if key in ['normal40','strict','normal30','normal'] and mask.sum()>100:
    record(r[:2,mask],'all_'+tag+'_'+key)
 R.save('cases','case seed rows '+' '.join(tests)+' medianFL within_original_FL median_peak_drag shift_median_km shift_p95_km max_Hz max_seam_ms',q)
 R.save('centers','case n grid_mass region100_prior25 region100_raw_glide',checks)
 R.save('score','case detection glide lat lon delta_km peak original_rank original_mass original_ten best_ten overlap no_bathy total_variation',R.results)
if __name__=='__main__':stats()
