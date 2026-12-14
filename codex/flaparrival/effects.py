from coast import *
raw=list(csv.DictReader(open('factor.csv')))
def arr(col):
 data={(r['grid'],int(r['seed']),r['site']):float(r[col]) for r in raw}
 assert len(data)==120==len(raw)
 return np.array([[[data[g,j,s]for s in ('A','SE')]for j in range(71311,71323)]for g in names])
names=['coarse','daily','spatial','native','half']
rng=np.random.default_rng(5520)
ix=rng.integers(12,size=(16384,12));rows=[];effect=[]
for key in ['hit','lower','upper','censored']+[p+str(i)for p in ('average','water','held','exits')for i in range(8,13)]:
 v=arr(key);d=v[:,:,0]-v[:,:,1]
 for i,g in enumerate(names):
  z=d[i];ci=np.quantile(z[ix].mean(1),[.025,.975])
  rows.append([key,g,*v[i].sum(0),*v[i].mean(0)/20.48,z.mean()/20.48,*ci/20.48,(z>0).sum(),(z<0).sum()])
 for spec,z in [('time_coarse',d[1]-d[0]),('space_sparse',d[2]-d[0]),('time_fine',d[3]-d[2]),('space_daily',d[3]-d[1]),('interaction',d[3]-d[2]-d[1]+d[0]),('total',d[3]-d[0]),('half',d[4]-d[3])]:
  effect.append([key,spec,z.mean()/20.48,*np.quantile(z[ix].mean(1),[.025,.975])/20.48,(z>0).sum(),(z<0).sum()])
save('rates','metric grid sumA sumSE pctA pctSE difference_pp low high positive negative',rows)
save('effects','metric contrast difference_pp low high positive negative',effect)
