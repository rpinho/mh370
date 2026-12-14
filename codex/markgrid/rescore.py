from rank import *
def run():
 table=[];grids=[]
 for j in range(5):
  a=[np.load(f'seeds/s{j}_{i}.npz')for i in range(2)]
  lat,lon,chi=[np.concatenate([t[k]for t in a]) for k in ('end_lat','end_lon','chi2_red')]
  ids=cKDTree(xyz(lo,la)).query(xyz(lon,lat))[1]
  px=dist[ids];py=np.sign(sat(lon,lat)-sat(lo[ids],la[ids]))*geo.inv(lon,lat,lo[ids],la[ids])[2]/1852
  weight=normal(np.exp(np.clip(-6*(chi-chi.min()),-30,0)))
  fine=(np.diff(ndtr((s[:,None]-px)/3),axis=0)*weight)@np.diff(ndtr((d[:,None]-py)/3),axis=0).T
  assert fine.sum()>.999
  if j==0:assert np.max(abs(fine-B))<1e-12
  grids.append(fine)
  table.append([j,len(lat),*[len(np.unique(r['f']))for r in a],fine.sum(),np.median(lat),np.mean(lat)])
  record('rep'+str(j),b=fine)
 record('new_mean',b=np.mean(grids[1:],axis=0))
 save('generations','seed n roots_a roots_b mass median_lat mean_lat',table)
 save('restarts','case detection glide lat lon delta_km peak original_rank original_mass original_ten best_ten overlap no_bathy total_variation',results)
 save('newrank','case rank i j lat lon mass',details)
 for tag,q in zip(['original','new_mean'],[grids[0],np.mean(grids[1:],axis=0)]):
  baseline=score(A,q)[1]
  ia=normal(A*L);ib=normal(q*L)
  da=(ia*pod).sum();db=(ib*pod).sum()
  print(tag,'equal after search from initial glide', (1-da)/(2-da-db), 'from pod multiplier',.5/(.75*da-.25*db))
  out=[]
  for k,b in enumerate(grids):
   blocks2=blocks(score(A,b)[1])
   targets=top(blocks(baseline))
   out.append([k,blocks2[tuple(targets.T)].sum(),*[blocks2[tuple(target)]for target in targets]])
  save(tag+'_mass','run mass '+' '.join('r'+str(h)for h in range(1,11)),out)
if __name__=='__main__':run()
