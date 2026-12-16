from pulses import *
def run():
 rng=np.random.default_rng(37014);items=[back(q)for q in sites]
 old=distances(lat,arc(lat))/1.48;new=distances(lat,ref(lat))/1.48
 sample=np.arange(-1800,5400)
 base=np.array([np.interp(sample,tm,r)for tm,x,fs,a,b,r in items]).clip(0,10)
 masks=[('pair',np.array([v['station']in ['PAF','RER']for v in sites])),('islands',np.array([v['network']in ['G','II']for v in sites])),('all',np.ones(14,bool))]
 assert sum(masks[1][1])==6
 null={k:beam(base,v,-1500,-900,10)['peak']for k,v in [('published',old),('reference',new)]}
 records=[]
 for j,y in enumerate(lat):
  for t0 in [1200,1350,1440]:
   wave=[packet(rng,fs,1,5)[0]*5 for tm,x,fs,a,b,r in items]
   for jitter in [0,8]:
    v=base.copy()
    for i,(tm,x,fs,a,b,r) in enumerate(items):
     if jitter and not masks[1][1][i]:continue
     t=t0+new[i,j]+rng.uniform(-jitter,jitter)
     start=int(np.rint((t-tm[0])*fs))
     assert start>=0 and start+len(wave[i])<len(x)
     h=x.copy();h[start:start+len(wave[i])]+=wave[i]
     c=recursive_sta_lta(h,fs*10,fs*120)
     v[i]=np.interp(sample,tm,c).clip(0,10)
     if j in (0,15,30):
      local=trial(x,fs,a,b,np.array([start]),wave[i][None])
      assert max(abs(c[start:start+len(wave[i])]-local[0]))<1.e-8
    for name,mask in masks:
     if jitter and name!='islands':continue
     for grid,tt in [('published',old),('reference',new)]:
      z=beam(np.where(mask[:,None],v,base),tt,1140,1500,5)
      hit=int(z['n3']>=3 and z['peak']>max(2.2,null[grid]*1.15))
      records.append(dict(mode=name,jitter=jitter,grid=grid,true_lat=y,true_time=t0,**z,hit=hit))
 wr('network_trials',records)
 rows=[]
 for name,jitter,grid in sorted(set((v['mode'],v['jitter'],v['grid'])for v in records)):
  group=[q for q in records if (q['mode'],q['jitter'],q['grid'])==(name,jitter,grid)]
  x=[q for q in group if q['hit']];near=[q for q in x if abs(q['lat']-q['true_lat'])<=.5 and abs(q['t']-q['true_time'])<=10]
  row=dict(mode=name,jitter=jitter,grid=grid,n=len(group),hit=len(x),near=len(near),median=np.median([q['peak']for q in group]))
  print(*row.values());rows.append(row)
 wr('network_recovery',rows)
if __name__=='__main__':run()
