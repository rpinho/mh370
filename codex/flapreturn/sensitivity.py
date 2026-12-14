from score import *
def read(name):
 with open(name+'.csv') as f:
  return [{k:v if k in('id','site','mode','task')else int(v)if k in('y','year','block','entry','t')else float(v)for k,v in r.items()}for r in csv.DictReader(f)]
def subset(v,y):
 return dict(v,y=y)
def assess():
 V=list(csv.DictReader(open('registered_events.csv')))
 V=[v for v in V if v['site']in primary+[transfer]]
 M={(v['site'],v['id']):v for v in V}
 rows=read('windows');pred=read('pred')
 a=[e for e in rows if e['task']=='L1' and e['site']in primary]
 out=[]
 for case in ['copy','lag48','end10','inbound_age']:
  t=[]
  for e in a:
   v=M[(e['site'],e['id'])]
   if case=='lag48' and float(v['days'])<=3:continue
   if case=='inbound_age' and(v['observed_inbound']!='True'or float(v['age_days'])<=7):continue
   if case=='end10'and e['y']==1 and v['ground10']!='ground':continue
   if e['y']!=-1:t.append(e)
  z=[]
  for block in [2008,2014,2020]:
   users={v['id']for v in V if block<=int(v['time'][:4])<=block+5}
   L=hour(f'{block}-01-01T00:00:00Z')
   tr=[r for r in t if r['entry']<L-720 and r['id']not in users]
   te=[r for r in t if block<=r['year']<block+6]
   y=avg(tr,'y')
   for keys,key in [(labels[:7],'motion'),(labels[:2],'start_current'),(labels[4:6],'direction'),(['current_km'],'shore')]:
    p=ridge(np.array([[v[k]for k in keys]for v in tr]),y,np.array([[v[k]for k in keys]for v in te]))
    for row,pi in zip(te,p):row[key]=pi
   z.extend(te)
  y=avg(z,'y')
  for key in ['motion','start_current','direction','shore']:
   p=avg(z,key)
   out.append(dict(case=case,model=key,n=len(y),ground=y.sum(),auc=auc(y,p),brier=((p-y)**2).mean()))
 save('challenge',out)
 g=[v for v in pred if v['mode']=='forward' and v['task']=='L1' and v['site']in primary and v['y']!=-1]
 assert abs(out[0]['auc']-auc(avg(g,'y'),avg(g,'motion')))<1e-5
 rng=np.random.default_rng(481923)
 y=avg(g,'y');p=avg(g,'motion');index=avg(g,'block')+(avg(g,'site')==primary[0])
 grouped=[np.where(index==k)[0]for k in np.unique(index)]
 rs=[]
 for j in range(3000):
  scrambled=y.copy()
  for u in grouped:scrambled[u]=rng.permutation(y[u])
  rs.append(auc(scrambled,p))
 print('site-block shuffled',np.mean(rs),np.quantile(rs,[.025,.975]),max(rs),'observed',auc(y,p))
 assert max(rs)<auc(y,p)
 save('shuffle',[dict(n=len(rs),mean=np.mean(rs),max=max(rs),low=np.quantile(rs,.025),high=np.quantile(rs,.975),observed=auc(y,p))])
 # Forecast exposure calibration within coasts. Each ID or year cluster contains numerator and denominator.
 R=[]
 for cohort in primary+['both',transfer,'allReunion']:
  for method in ['zone100','zone25']:
   base=[v for v in pred if v['mode']==('retro'if cohort=='allReunion'else'forward') and v['site']in(primary if cohort=='both'else[transfer if cohort=='allReunion'else cohort])and v['task']=='day'and v['y']>=0 and v[method]>0]
   for key in ['id','year']:
    ids,ix=np.unique(avg(base,key),return_inverse=True)
    n=len(ids)
    draws=rng.multinomial(n,np.ones(n)/n,size=2000)
    a=draws@np.bincount(ix,avg(base,'y'));b=draws@np.bincount(ix)
    lo,hi=np.quantile(a/b,[.025,.975])
    R.append(dict(site=cohort,method=method,cluster=key,units=n,days=len(base),ground=avg(base,'y').sum(),lo=lo,hi=hi))
 save('calibration',R)
 return V,pred
def check(V,pred):
 # Rebuild daily windows from official first outcome and trajectory timestamps.
 m,pos=parse();D=distances(pos[:,1:],'gshhg_high.zip')
 M={x['id']:x for x in m}
 expected={(e['site'],e['id'],e['t']):e for e in pred if e['task']=='day'and e['mode']=='forward'}
 c=collections.Counter()
 for e in V:
  if int(e['time'][:4])<2008:continue
  start=hour(e['time']+':00:00Z');end=hour(e['when']+':00:00Z')
  k=M[e['id']];L=k['begin'];u=k['stop']
  timepoints=pos[L:u,0]
  j=L+np.where(timepoints==start)[0][0]
  for phase in [0,6,12,18]:
   for a in range(start+phase,min(end,start+697),24):
    z=j+(a-start)//6
    if z>=u or pos[z,0]!=a:break
    if end>a+24 or e['result']in ('escape','retained'):y=0
    elif e['result']=='ground':y=1
    else:y=-1
    sk=D[shore(e['site'])][z];big=D['center'][z] if e['site']==transfer else sk
    if phase==0:
     g=expected.pop((e['site'],e['id'],(a-start)//24))
     assert g['y']==y and g['zone25']==float(sk<=25)*.15 and g['zone100']==float(big<=100)*.15
    for rule,ok in [('zone25',sk<=25),('zone100',big<=100)]:
     if ok:c[e['site'],phase,rule,y]+=1
 assert not expected
 out=[]
 for site in primary+[transfer]:
  for phase in [0,6,12,18]:
   for r in ['zone25','zone100']:
    m,a,b=[c[site,phase,r,y] for y in [-1,0,1]]
    out.append(dict(site=site,phase=phase,method=r,ground=b,known=a+b,unknown=m,rate=b/(a+b)))
 save('clock',out)
 print('daily labels, exposure reproduced')
if __name__=='__main__':check(*assess())
