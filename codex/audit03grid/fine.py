"""Counterchecks after seeing the aligned trials. Same six-channel pulses are reused for every map."""
from pulses import *
fine_lat=np.linspace(-25,-40,301)
def scan(v,tt,start,end):
 origins=np.arange(start,end+1);it=np.rint(tt).astype(int)+1800
 assert it.min()+start>=0 and it.max()+end<7200
 a=np.zeros((len(fine_lat),len(origins)));n=np.zeros_like(a)
 for x,y in zip(v,it):
  vals=x[y[:,None]+origins];a+=vals;n+=vals>=3
 a/=len(v);i,j=np.unravel_index(a.argmax(),a.shape)
 return dict(peak=a[i,j],n3=int(n[i,j]),lat=fine_lat[i],t=origins[j])
def run():
 rng=np.random.default_rng(37015);items=[back(q)for q in sites]
 grids={'published':distances(fine_lat,arc(fine_lat))/1.48,'reference':distances(fine_lat,ref(fine_lat))/1.48}
 sample=np.arange(-1800,5400)
 base=np.array([np.interp(sample,tm,r)for tm,x,fs,a,b,r in items]).clip(0,10)
 null={k:scan(base,v,-1500,-900)['peak']for k,v in grids.items()}
 target=[]
 for grid,tt in grids.items():
  z=scan(base,tt,1140,1500)
  target.append(dict(grid=grid,**z,nullmax=null[grid],matched=scan(base,tt,-1500,-1140)['peak'],detected=int(z['n3']>=3 and z['peak']>max(2.2,null[grid]*1.15))))
 wr('fine_target',target);print(target,flush=True)
 records=[]
 for case in ['published','reference','between']:
  for j in range(90):
   y=lat[j%30]
   t0=[1200,1350,1440][j//30]
   if case=='between':
    y-=rng.random()*.5;t0+=rng.random()*5-2.5
   pos=arc(y) if case=='published'else ref(y)
   arrival=distances(np.array([y]),np.array([pos]))[:,0]/1.48
   for jitter in [0,8] if case=='between'else [0]:
    v=base.copy()
    for i,(tm,x,fs,a,b,r) in enumerate(items):
     if sites[i]['network']not in ('G','II'):continue
     t=t0+arrival[i]+rng.uniform(-jitter,jitter)
     start=int(np.rint((t-tm[0])*fs))
     h=x.copy();h[start:start+fs*5]+=packet(rng,fs,1,5)[0]*5
     c=recursive_sta_lta(h,fs*10,fs*120)
     v[i]=np.interp(sample,tm,c).clip(0,10)
    if case!="between":continue
    for grid,tt in grids.items():
     z=scan(v,tt,1140,1500)
     hit=int(z['n3']>=3 and z['peak']>max(2.2,null[grid]*1.15))
     records.append(dict(truth=case,jitter=jitter,grid=grid,true_lat=y,true_time=t0,**z,hit=hit))
 wr('fine_trials',records)
 rows=[]
 for truth,jitter,grid in sorted(set((v['truth'],v['jitter'],v['grid'])for v in records)):
  group=[q for q in records if (q['truth'],q['jitter'],q['grid'])==(truth,jitter,grid)]
  found=[q for q in group if q['hit']]
  row=dict(truth=truth,jitter=jitter,grid=grid,n=len(group),hit=len(found),median=np.median([q['peak']for q in group]))
  print(*row.values());rows.append(row)
 wr('fine_recovery',rows)
if __name__=='__main__':run()
