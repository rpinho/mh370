from sensitivity import *
def run():
 rows=read('windows'); cutoff=hour('2008-01-01T00:00:00Z')
 ids={v['id']for v in csv.DictReader(open('registered_events.csv'))if v['site']in primary+[transfer] and int(v['time'][:4])>=2008}
 assert all(e['id']in ids for e in rows if e['year']>=2008)
 out=[]
 for task in ['L1','L2','day']:
  for location in ['both']+primary:
   source=primary if location=='both' else [s for s in primary if s!=location]
   destination=primary if location=='both' else [location]
   train=[e for e in rows if e['entry']+720<cutoff and e['task']==task and e['id']not in ids and e['site']in source and e['y']>=0]
   test=[e for e in rows if e['year']>=2008 and e['task']==task and e['site']in destination and e['y']>=0]
   assert not set(e['id']for e in train)&ids
   A=forecasts(train,test);B=forecasts(train,[dict(v,y=1-v['y'])for v in test])
   for k in models:
    p=avg(A,k);y=avg(A,'y')
    assert np.array_equal(p,avg(B,k))
    out.append(dict(destination=location,task=task,method=k,train=len(train),train_ground=sum(e['y']for e in train),known=len(test),ground=y.sum(),forecast=p.sum()if k!='rankkm'else'',auc=auc(y,p),brier=((p-y)**2).mean()if k!='rankkm'else''))
 save('once',out)
if __name__=='__main__': run()
