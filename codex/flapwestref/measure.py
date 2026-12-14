from geo import *
N=18432
def score(p):
 query=np.ones(len(p))*np.inf
 m=(p[:,0]>111.5)&(p[:,0]<124)&(p[:,1]>-37)&(p[:,1]<-17)
 src=p[m]
 if len(src):
  # 0.1 degree grid bound: approx lat 5.6 km and lon 5.6 km, maximum 8 km
  idx=np.round((src-[111,-37])*10).astype(int)
  flat=idx[:,0]*210+idx[:,1];unique,reverse=np.unique(flat,return_inverse=True)
  z=np.column_stack((unique//210,unique%210))/10+[111,-37]
  first=T.query(xyz(z),distance_upper_bound=85)[0][reverse]
  close=np.isfinite(first)
  query[np.flatnonzero(m)[close]]=classify(src[close])
 return query
def process(path):
 vals=np.load(path);w=vals['west'].astype(float);end=vals['end']
 assert end.shape==(N,4)and np.all(np.isfinite(end))and np.isin(end[:,3],[0,1,2]).all()
 assert np.all((end[:,3]!=0)|(end[:,2]==300))
 assert np.all(w[:,:2]==np.floor(w[:,:2]))
 t=w[:,0].astype(int);ix=w[:,1].astype(int);p=w[:,2:]
 assert np.all((ix>=0)&(ix<N)) and np.all(t<=end[ix,2]*4)
 assert np.all((p[:,0]>=110)&(p[:,0]<=122)&(p[:,1]>=-36)&(p[:,1]<=-18))
 order=np.lexsort((t,ix));t=t[order];ix=ix[order];p=p[order]
 assert np.all(np.diff(t)[np.diff(ix)==0]>0)
 d=score(p)
 term=classify(end[:,:2].copy())
 inside=((end[:,0]>=110)&(end[:,0]<=122)&(end[:,1]>=-36)&(end[:,1]<=-18))
 first=np.full(N,1e6);np.minimum.at(first,ix,t/4)
 last=np.full(N,-1.);np.maximum.at(last,ix,t/4)
 def mins(m):
  r=np.full(N,np.inf);np.minimum.at(r,ix[m],d[m]);return r
 byday={day:mins(t<=day*4)for day in (240,270,300)}
 a=byday[270]
 dayonly=mins((t<=1080)&(t%4==0))
 before=end[:,2]<=270
 stops=end[:,3]
 cens=(end[:,2]<270)&(stops!=0)
 term_hit=before&(term<=50)
 # consecutive-pair interpolation only if both observations not a hit
 m=(np.diff(ix)==0)&(np.diff(t)==1)&(t[1:]<=1080)&(a[ix[1:]]>50)
 seg=np.flatnonzero(m)
 near=seg[(d[seg]<85)|(d[seg+1]<85)]
 sep=dist(p[near],p[near+1])
 # if two distances exceed 50 and their sum exceeds 100+step, triangle inequality excludes a crossing
 maybe=near[(d[near]+d[near+1])<100+sep+.01]
 interp=np.zeros(N,bool)
 if len(maybe):
  q=p[maybe,None]+(p[maybe+1,None]-p[maybe,None])*(np.arange(1,32)/32)[None,:,None]
  k=classify(q.reshape(-1,2)).reshape(len(maybe),31).min(1)
  interp[ix[maybe[k<=50]]]=True
 counts=[]
 for group in range(9):
  sel=np.arange(N)//2048==group
  def ct(x):return int(np.count_nonzero(sel&x))
  out=dict(scenario=path.stem,group=group,n=ct(sel),west270=ct(first<=270),hit50=ct(a<=50),daily=ct(dayonly<=50),interp_extra=ct(interp),hit25=ct(a<=25),hit75=ct(a<=75),day240=ct(byday[240]<=50),day300=ct(byday[300]<=50),low1=ct(a<=49),high1=ct(a<=51),low5=ct(a<=45),high5=ct(a<=55),ambiguous1m=ct((a>49.999)&(a<=50.001)),stopped_before=ct(cens),early_dry=ct(cens&(stops==2)),early_exit=ct(cens&(stops==1)),dry_nohit=ct(cens&(stops==2)&(a>50)),exit_nohit=ct(cens&(stops==1)&(a>50)),observed_270=ct((a<=50)|~cens),terminal_extra=ct((a>50)&term_hit),term_extra_outside=ct((a>50)&term_hit&~inside),last_record_dry=ct(cens&(stops==2)&(last>=0)&(last<=end[:,2])),nearest_first=ct((first<=270)&(first>0)))
  counts.append(out)
 np.savez_compressed('../scratch/'+path.stem+'.npz',a=a,term=term,interp=interp)
 print(path.stem,sum(r['hit50']for r in counts),len(maybe),sum(r['interp_extra']for r in counts),flush=True)
 return counts
if __name__=='__main__':
 import concurrent.futures as cf
 Path('../scratch').mkdir(exist_ok=True)
 with cf.ProcessPoolExecutor(3)as workers:
  rows=[r for q in workers.map(process,sorted(data.glob('*.npz')))for r in q]
 save('results',rows)
