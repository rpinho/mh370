from study import *
from scipy.special import expit
from scipy.stats import rankdata
labels=['start_km','current_km','inward_kmd','net_kmd','east','north','near25','n100','n25']
primary=['Madagascar50','Mozambique50']
transfer='Reunion100'
def history(loc,shorekm,range100,task):
 # caller provides only prefix through the landmark observation
 assert len(loc)==len(shorekm)==len(range100) and (len(loc)-1)%4==0
 a=0 if task!='day' else max(len(loc)-5,0)
 d=shorekm[a:];age=(len(d)-1)/4
 if age>0:
  theta,_,net=G.inv(*loc[a],*loc[-1]);theta=np.deg2rad(theta)
  speed=net/1000/age
  east,north=(np.sin(theta),np.cos(theta)) if net>0 else (0.,0.)
  radial=(d[0]-d[-1])/age
 else:speed=east=north=radial=0.
 return dict(zip(labels,[d[0],d[-1],radial,speed,east,north,np.mean(d<=25),int(sum(range100[::4]<=100)),int(sum(shorekm[::4]<=25))]))
def one(v,loc,skm,broad,f,task):
 end=float(v['days']);day=f//4
 if end<=day:return None
 endclass=v['result']
 if task=='day' and end>day+1:endclass='survived'
 y=-1 if endclass.startswith('censored') else int(endclass=='ground')
 a=dict(id=v['id'],site=v['site'],year=int(v['time'][:4]),entry=hour(v['time']+':00:00Z'),task=task,t=day,y=y,rad100=broad[f])
 a.update(history(loc[:f+1],skm[:f+1],broad[:f+1],task))
 return a
def data():
 meta,pos=parse()
 D=distances(pos[:,1:],'gshhg_high.zip')
 M={m['id']:m for m in meta};rows=[];counts=collections.Counter()
 events=[v for v in csv.DictReader(open('registered_events.csv'))if v['site']in primary+[transfer]]
 assert len(events)==744
 for v in events:
  s=v['site'];m=M[v['id']];b=m['begin'];u=m['stop'];t=hour(v['time']+':00:00Z')
  km=D[shore(s)];outer=D['center'] if s==transfer else km
  j=b+np.where(outer[b:u]<=radius(s))[0][0];assert pos[j,0]==t
  h=pos[j:u,0];loc=pos[j:u,1:];d=km[j:u];area=outer[j:u]
  end=float(v['days']);reason=v['result'].split('_')[0]
  assert t+24*end==hour(v['when']+':00:00Z')
  if reason=='ground':
   assert m['death']==1 and m['last']==t+24*end
  if reason=='escape':assert area[np.where(h==t+24*end)[0][0]]>2*radius(s)
  for task,day in [('L0',0),('L1',1),('L2',2)]+[('day',k)for k in range(30)]:
   f=day*4
   group=s,task,'forward' if int(v['time'][:4])>=2008 else 'early'
   if end<=day:
    if task!='day':counts[group+('prior_'+reason,)]+=1
    continue
   if len(h)<=f or not np.array_equal(h[:f+1],t+np.arange(f+1)*6):
    counts[group+('incomplete_history',)]+=1;continue
   a=one(v,loc,d,area,f,task)
   counts[group+({-1:'censored',0:'no_ground',1:'ground'}[a['y']],)]+=1
   rows.append(a)
   # replace everything strictly in the future with finite adversarial values
   future=np.array([1.,2000.])
   z=one(v,np.vstack([loc[:f+1],[[5,-3],[150,42]]]),np.r_[d[:f+1],future],np.r_[area[:f+1],future],f,task)
   assert a==z
 save('flow',[dict(site=s,task=a,era=g,outcome=r,n=n)for (s,a,g,r),n in sorted(counts.items())])
 return events,rows
def ridge(A,Y,B):
 # solve penalized logistic likelihood by Newton, free intercept
 mu=A.mean(axis=0);scale=A.std(axis=0);scale[scale<1e-8]=1
 X=np.c_[np.ones(len(A)),(A-mu)/scale];U=np.c_[np.ones(len(B)),(B-mu)/scale]
 w=np.zeros(X.shape[1]);w[0]=np.log(Y.mean()/(1-Y.mean()))
 lam=2*np.eye(len(w));lam[0,0]=0
 def risk(q):return (np.logaddexp(0,X@q)-Y*(X@q)).sum()+.5*q@lam@q
 for i in range(80):
  p=expit(X@w);grad=X.T@(p-Y)+lam@w
  if max(abs(grad))<1e-7:break
  H=X.T@((p*(1-p))[:,None]*X)+lam
  d=np.linalg.solve(H,grad)
  while risk(w-d)>risk(w)+1.e-11:d*=.5
  w-=d
 else:raise RuntimeError('ridge')
 return expit(U@w)
models=['base','initial','shore','motion','zone100','zone25','rankkm']
def forecasts(train,test):
 def matrix(S):return np.array([[e[k]for k in labels]for e in S])
 A=matrix(train);B=matrix(test);Y=np.array([e['y']for e in train],float)
 assert min(Y)==0 and max(Y)==1
 p={'base':np.full(len(B),Y.mean())}
 for key,idx in [('initial',[0]),('shore',[1]),('motion',list(range(7)))]:p[key]=ridge(A[:,idx],Y,B[:,idx])
 p['rankkm']=-B[:,1]
 if test[0]['task']=='day':
  p['zone100']=.15*np.array([e['rad100']<=100 for e in test])
  p['zone25']=.15*(B[:,1]<=25)
 else:
  p['zone100']=1-.85**B[:,7];p['zone25']=1-.85**B[:,8]
 return [{**v,**{k:p[k][i] for k in models}}for i,v in enumerate(test)]
def splits(events,rows):
 predictions=[];audit=[]
 for mode,years in [('forward',[2008,2014,2020]),('retro',[1986,1992,1998,2004,2010,2016,2022])]:
  for start in years:
   stop=min(start+6,2026)
   lower=hour(f'{start}-01-01T00:00:00Z');upper=hour(f'{stop}-01-01T00:00:00Z')
   ids={v['id']for v in events if start<=int(v['time'][:4])<stop}
   for task in ['L0','L1','L2','day']:
    t=[x for x in rows if x['task']==task]
    train=[e for e in t if e['site']in primary and e['id']not in ids and e['y']>=0 and(e['entry']+720<lower or(mode=='retro'and e['entry']>=upper+720))]
    test=[e for e in t if start<=e['year']<stop and(mode=='forward'or e['site']==transfer)]
    if not test:continue
    assert not set(e['id']for e in train)&ids
    assert not set(e['year']for e in train)&set(range(start,stop))
    assert all(e['entry']+720<lower or e['entry']>=upper+720 for e in train)
    audit.append(dict(mode=mode,start=start,stop=stop-1,task=task,n=len(train),pos=sum(e['y']for e in train),train_ids=len({e['id']for e in train}),holdout=len(test),test_ids=len({e['id']for e in test})))
    predictions.extend([dict(mode=mode,block=start,**v)for v in forecasts(train,test)])
 save('audit',audit)
 return predictions
if __name__=='__main__':
 events,rows=data();save('windows',rows);pred=splits(events,rows);save('pred',pred)
 print(len(events),len(rows),len(pred))
