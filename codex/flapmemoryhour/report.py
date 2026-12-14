from model import *
def scores():
 q=np.genfromtxt('scores.csv',delimiter=',',names=True,dtype=None,encoding='ascii')
 return {n:q[n]for n in q.dtype.names}
def bins(m):
 d=m['coast_km']
 return {'0-25':d<25,'25-50':(d>=25)&(d<50),'0-50':d<50,'50-150':(d>=50)&(d<150),'150+':d>=150,'all':d>=0}
def subset(m,ix,tag):
 if tag=='hourly':return ix
 if tag=='zero_gap_gps':return ix&(m['reported_zero_all']==1)&(m['gps']==1)
 if tag.startswith('gmt'):return ix&(m['hour']%6==int(tag[-1]))
 if tag in ['six','hourly_paired']:return ix&(m['six_ok']==1)
 if tag=='nonoverlap':
  y=np.zeros(len(ix),bool);last={}
  for j in np.flatnonzero(ix):
   t=m['hour'][j];i=m['id'][j]
   if t>last.get(i,-1)+36:y[j]=True;last[i]=t
  return y
 if tag=='islandR':return ix&(m['island']==0)
 if tag=='islandM':return ix&(m['island']==1)
 raise ValueError(tag)
def roundr(v):return np.round(v,5).tolist()
def rows(m):
 files=[open(n+'.csv','w')for n in ['by_id','aggregate']]
 a,b=[csv.writer(f,lineterminator='\n')for f in files]
 names=['still','recent','gap','still_coast','recent_coast','gap_coast','recent_cos','gap_cos','recent_dir','gap_dir','recent_land','gap_land','recent_bias','gap_bias']
 common=['test','status','distance','horizon'];derived=['recent_skill','gap_skill','recent_coast_skill','gap_coast_skill']
 a.writerow(common+['ID','origins','gps']+names+derived)
 b.writerow(common+['ids','origins']+names+derived+['recent_wins','gap_wins','recent_loo_low','recent_loo_high','gap_loo_low','gap_loo_high','pooled_recent_skill','pooled_gap_skill'])
 for tag in ['nonoverlap','hourly','six','hourly_paired','zero_gap_gps','islandR','islandM']+['gmt'+str(i)for i in range(6)]:
  for flag in [0,1]:
   for box,inside in bins(m).items():
    ix=subset(m,inside&(m['flag']==flag),tag)
    ids=sorted(set(m['id'][ix]))
    if not ids:continue
    for h in ([6,12,24]if tag=='six'else [3,6,12,24]):
     head=[tag,'attached' if flag else 'lost',box,h]
     v=np.column_stack([m[('six_'if tag=='six'else '')+n+'_'+str(h)][ix]for n in names])
     assert np.all(np.isfinite(v))
     u=np.c_[v,v[:,0]-v[:,1],v[:,0]-v[:,2],v[:,3]-v[:,4],v[:,3]-v[:,5]]
     groups=[]
     for id in ids:
      g=m['id'][ix]==id
      r=u[g].mean(axis=0);groups.append(r)
      a.writerow(head+[id,g.sum(),m['gps'][ix][g][0]]+roundr(r))
     group=np.array(groups);sk=group[:,[-4,-3]];wins=(sk>0).sum(axis=0)
     if len(ids)>1:
      loo=(sk.sum(axis=0)-sk)/(len(ids)-1)
      bounds=roundr([loo[:,0].min(),loo[:,0].max(),loo[:,1].min(),loo[:,1].max()])
     else:bounds=['']*4
     b.writerow(head+[len(ids),ix.sum()]+roundr(group.mean(axis=0))+list(wins)+bounds+roundr(u[:,[-4,-3]].mean(axis=0)))
 for f in files:f.close()
if __name__=='__main__':rows(scores())
