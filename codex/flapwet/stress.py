from historical import *
def check_dates():
 r=np.random.default_rng(602)
 # Independent monthly signals, daily velocity states. Predictions nearest wet, grouped by ID.
 for injected in (False,True):
  passed=0
  for trial in range(3000):
   signal=r.normal(size=(12,30,2))
   truth=(signal[:,0] if injected else r.normal(size=(12,2)))+r.normal(scale=.25,size=(12,2))
   err=np.linalg.norm(signal-truth[:,None],axis=2)
   values=err.mean(0)
   rank=1+(values[1:]<=values[0]).sum()
   assert 1<=rank<=30 and rank==1+np.count_nonzero(values[1:]<=values[0])
   passed+=int(rank==1)
  print('rank 1',injected,passed)
  assert (passed>=2980 if injected else 55<passed<150)
def coherent():
 history=load_data();paths=getraw()
 starts=list(csv.DictReader(open('historical.csv')))
 dates=np.array(sorted(history))
 errors_by=defaultdict(list);distinct=[];rr=np.random.default_rng(2956)
 for a in starts:
  if a['dry']=='0':continue
  h=int(a['hour']);k=a['id'];loc,lost=paths[k,h]
  b=dt.datetime.fromtimestamp(h*3600,dt.timezone.utc)
  start=int(b.replace(day=1,hour=12).timestamp()/3600)
  nd=calendar.monthrange(b.year,b.month)[1]
  series=np.stack([history[start+j*24]for j in range(nd)])
  flag,n,c=fit(series,loc,.1,53.5,-23)
  assert flag
  d=(h-12)//24*24+12;j=(d-start)//24;f=(h-d)/24
  obs=delta(loc,paths[k,h+6][0])
  ii=(np.arange(nd)+j)%nd
  vv=n[ii]*(1-f)+n[(ii+1)%nd]*f
  # Keep unshifted observed time exact through month boundaries.
  if f and (j<0 or j+1>=nd):
   flag,q,_=fit(np.stack([history[d],history[d+24]]),loc,.1,53.5,-23)
   vv[0]=q[0]*(1-f)+q[1]*f
  err=errors(vv,obs)
  errors_by[k].append((b.year,err,float(a['shore']),int(lost),h))
 rows=[];sensitivity=[];previous=list(csv.DictReader(open('history.csv')))
 baseline={(a['id'],int(a['hour'])):a for a in previous if a['rule']=='dry'}
 for tag in ['all','3km','early','late','lost','first']:
  group={}
  for k,v in errors_by.items():
   sel=[a for a in v if (tag!='3km'or a[2]>3)and(tag!='early'or a[0]<2010)and(tag!='late'or a[0]>=2010)and(tag!='lost'or a[3])]
   if sel:group[k]=sel[:1] if tag=='first'else sel
  if not group:continue
  info=[];nulls=[];real=[]
  for k,v in sorted(group.items()):
   offsets=rr.integers(-13,14,16384)
   sims=[];true=[];symmetric=[]
   for y,e,d,loss,h in v:
    a=baseline[k,h]
    assert abs(e[0]-float(a['nearest']))<1e-5,(k,h,e[0],a)
    true.append([e[0],float(a['zero']),float(a['corner']),float(a['previous'])])
    symmetric.append([np.mean([e[s],e[-s]])for s in (1,3,7,12)])
    sims.append(e[offsets])
   m=np.mean(true,0);real.append(m[0]);nulls.append(np.mean(sims,axis=0))
   info.append([*m,*np.mean(symmetric,0)])
   if tag=='all':rows.append([k,len(v),*info[-1]])
  avg=np.mean(nulls,0);real=np.array(real)
  vals=np.array([(np.mean(np.delete(nulls,i,axis=0),axis=0)<=np.delete(real,i).mean()).mean()for i in range(len(real))])if len(real)>1 else np.zeros(1)
  sensitivity.append([tag,len(real),*np.round(np.mean(info,axis=0),6),np.median(avg),sum(avg<=real.mean()),len(avg),min(vals),max(vals)])
 save('ids','id n matched zero corner prev shift1 shift3 shift7 shift12',rows)
 save('sensitivity','scope ids matched zero corner prev shift1 shift3 shift7 shift12 nullmedian fewer n loo_min loo_max',sensitivity)
 unique={(r['id'],int(r['hour'])):r for r in previous if r['rule']=='wet'}
 print('unique wet comparisons',len(unique))
 output=[['Reunion','native','unique_wet',k,h,*[float(a[n])for n in ['zero','nearest','corner','previous']]] for (k,h),a in unique.items()]
 stats('unique',output)
if __name__=='__main__':check_dates();coherent()
