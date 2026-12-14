from run import *
def job(arg):
 seed,T=arg
 return seed,T,fly(draw(seed,N),Tend=T)
def test():
 times=list(range(45,91,5))
 full={}
 with ProcessPoolExecutor(3)as pool:
  for seed,T,z in pool.map(job,[(seed,T)for T in times for seed in seeds]):
   full.setdefault(T,[]).append(z)
 masks=np.array([[filters(z)['normal40']for z in vals]for vals in full.values()])
 keep=np.all(masks,axis=0)
 print('common path count',keep.sum(1))
 assert min(keep.sum(1))>1400
 table=[];Fs=[];noP=[]
 for T in times:
  row=[];grids=[]
  for i,z in enumerate(full[T]):
   m=keep[i];r=z[:,m]
   f=fine(*r[:2],G.normal(np.ones(m.sum())))
   grids.append(f)
   R.record(str(T)+'_'+str(i),b=f)
   row.append(R.results[-1][7])
  pooled=np.concatenate([z[:,m]for z,m in zip(full[T],keep)],axis=1)
  f=np.average(grids,weights=keep.sum(1),axis=0)
  Fs.append(f)
  R.record(str(T)+'_all',b=f)
  old=R.results[-1]
  R.record(str(T)+'_nomask',b=f,P=0*G.pod)
  noP.append(R.results[-1][7])
  u=G.blocks(G.score(G.A,f)[1])
  table.append([T,*row,old[7],old[8],old[9],u.max(),old[5],noP[-1],np.median(pooled[2]),np.mean((pooled[2]>=180)&(pooled[2]<=260))])
 for tag,b in [('45_75',np.mean(Fs[:7],axis=0)),('45_90',np.mean(Fs,axis=0))]:
  np.save(tag+".npy",b)
  for P in (1,.9,.5,0):
   R.record(tag+'_'+str(P),b=b,P=G.pod*P)
 R.save('paired','seconds rank1 rank2 rank3 original_rank original_mass original_ten peak delta_km rank_without_pod medianFL fraction_in_FL',table)
 R.save('pairedscores','case detection glide lat lon delta_km peak original_rank original_mass original_ten best_ten overlap no_bathy total_variation',R.results)
if __name__=='__main__':test()
