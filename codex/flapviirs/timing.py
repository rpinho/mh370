from anchors import anchors
from verify import *
D,R=read()
for n,b,u in anchors():
 q=field(n,b,u)
 if not q:print('missing anchor',n);continue
 a,rec=q
 D[n]=a;R[n]=dict(name=n,**stats(a),**rec)
 reference(n,b,u,R[n])
dy=[];sets=[];trials=[]
for b in bands:
 for q in [50,64]:
  a=D[f'DAY_2014{q:03}_{b}']
  assert R[f'DAY_2014{q:03}_{b}']['end']<'2014-03-08'
  for y in years:
   n=f'DAY_{y}{q:03}_{b}'
   if n not in R:continue
   v=R[n];f,delta=paired(a,D[n])
   dy.append(dict(band=b,doy=q,year=y,version=v['version'],start=v['start'],end=v['end'],mean=v['mean'],coverage=v['coverage'],common=f,diff_2014=delta))
  for t in (0,.10,.25,.5):
   z=[x for x in dy if x['year']!=2014 and x['doy']==q and x['band']==b and x['common']>=t and x['common']>0]
   print('anchor',b,q,t,'wins',sum(v['diff_2014']>0 for v in z),len(z))
  for period in [57,65,73,81,89,97]:
   pre=D[f'DAY_2014{q:03}_{b}'];post=D[f'8D_2014{period:03}_{b}'];m=np.isfinite(pre)&np.isfinite(post)
   sets.append(dict(band=b,day=q,period=period,common=W[m].sum()/W.sum(),matched_day=avg(np.where(m,pre,np.nan)),matched_period=avg(np.where(m,post,np.nan)),period_minus_day=avg(post-pre)))
 for j in list(days)+['pre','five','post']:
  ds=([j] if type(j)==int else {'pre':range(1,58,8),'post':range(73,114,8),'five':range(65,98,8)}[j])
  for ver in ['strict','nonleap','all']:
   a=[]
   for y in years:
    keys=[f'8D_{y}{i:03}_{b}' for i in ds]
    if (ver=='nonleap' and y%4==0) or any(n not in R or R[n]['period']!='8-day' or (ver=='strict' and R[n]['version']!='R2022.0') for n in keys):
     a.append(np.nan);continue
    a.append(np.mean([R[n]['mean'] for n in keys]))
   trials.append(dict(band=b,test=ver,period=j,rank=rank(np.array(a)),n=np.isfinite(a).sum()))
save('anchor',dy);save('timing',sets);save('stress',trials)
