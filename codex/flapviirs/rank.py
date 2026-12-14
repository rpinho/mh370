from measure import *
def rank(v,t=2):
 x=v[t]
 if not np.isfinite(x):return np.nan
 return 1+sum(v>x)+(sum(v==x)-1)/2
def paired(a,b):
 ok=np.isfinite(a)&np.isfinite(b)
 diff=avg(a-b)
 return float(np.sum(W[ok])/np.sum(W)),diff
def window(b,k,d,r,label):
 ds=list(k)
 mat=np.full((len(years),len(ds),48,120),np.nan)
 for i,y in enumerate(years):
  for j,q in enumerate(ds):
   name=f'8D_{y}{q:03}_{b}'
   if name in d and r[name]['period']=='8-day' and r[name]['version'].startswith('R2022.'):
    mat[i,j]=d[name]
 v=np.array([[avg(x) for x in row] for row in mat]);c=np.array([[coverage(x) for x in row] for row in mat])
 joint=np.array([[r.get(f'8D_{y}{q:03}_{b}',{}).get('joint',np.nan) if np.isfinite(v[i,j]) else np.nan for j,q in enumerate(ds)] for i,y in enumerate(years)])
 med=np.array([[np.nanmedian(x) if np.isfinite(x).any() else np.nan for x in row] for row in mat])
 plain=np.array([[np.nanmean(x) if np.isfinite(x).any() else np.nan for x in row] for row in mat])
 scores=v.mean(1);ok=np.isfinite(scores)
 i=2;assert years[i]==2014 and ok[i]
 pairs=[];high=np.nanmax(np.delete(scores,i))
 competitors=[y for j,y in enumerate(years) if scores[j]>scores[i]]
 matched=[]
 for j,y in enumerate(years):
  if j==i:continue
  vals=[paired(a,z) for a,z in zip(mat[i],mat[j])]
  minfrac=np.min(np.array(vals)[:,0])
  delta=np.mean(np.array(vals)[:,1])
  pairs.append(dict(band=b,period=label,year=y,mean=scores[j],min_area=c[j].min(),min_matched=minfrac,diff2014=delta))
  if np.isfinite(delta):matched.append((minfrac,delta))
 y=[v for v in matched if v[0]>=.25]
 def check(sa):return rank(np.where(c.min(1)>=sa,scores,np.nan))
 return dict(band=b,period=label,mean=scores[i],cov=c[i].mean(),mincov=c[i].min(),rank=rank(scores),n=sum(ok),higher=' '.join(map(str,competitors)),max_other=high,median_other=np.nanmedian(np.delete(scores,i)),medianrank=rank(med.mean(1)),plainrank=rank(plain.mean(1)),joint_rank=rank(joint.mean(1)),quarter_rank=check(.25),quarter_n=sum(c.min(1)>=.25),half_rank=check(.5),half_n=sum(c.min(1)>=.5),matched_wins=sum(x[1]>0 for x in matched),matched_n=len(matched),common25_wins=sum(x[1]>0 for x in y),common25_n=len(y)),pairs
def daily(b,d,r):
 rows=[];table=[]
 for q in range(1,121):
  n=f'DAY_2014{q:03}_{b}'
  if n not in r:continue
  row=r[n];date=row['url'].split('/')[-1].split('.')[1]
  assert date[:4]=='2014'
  rows.append(dict(band=b,day=q,date=date,global_end=row['end'],strict_pre=int(row['end']<'2014-03-08'),coverage=row['coverage'],mean=row['mean'],median=row['median'],joint=row['joint']))
 for start,end in [(1,59),(60,66),(67,73),(74,120),(1,66)]:
  for cut in [0,.10,.25,.50]:
   sel=[a for a in rows if start<=a['day']<=end and a['coverage']>=cut and a['coverage']>0 and (end!=66 or a['strict_pre'])]
   vals=np.array([z['mean'] for z in sel]); dates=' '.join(z['date'] for z in sel)
   table.append(dict(band=b,start=start,end=end,threshold=cut,n=len(sel),mean=np.mean(vals) if len(sel) else np.nan,median=np.median(vals) if len(sel) else np.nan,max=np.max(vals) if len(sel) else np.nan,dates=dates))
 return rows,table
if __name__=='__main__':
 d,r=read()
 windows=[(str(q),[q]) for q in days]+[('pre',range(1,58,8)),('five',range(65,98,8)),('post',range(73,114,8))]
 a=[];pairs=[];dy=[];t=[]
 for b in bands:
  for label,ds in windows:
   z,y=window(b,ds,d,r,label);a.append(z);pairs.extend(y)
  z,y=daily(b,d,r);dy.extend(z);t.extend(y)
 save('ranks',a);save('comparisons',pairs);save('daily',dy);save('periods',t)
