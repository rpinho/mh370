from evaluate import *
from itertools import product
def scores(v):
 d=v[:,1]-v[:,0]
 m=np.median(d);flip=np.array(list(product([-1,1],repeat=len(v))))
 loo=[np.median(np.delete(d,i))for i in range(len(v))]
 return [len(v),*np.median(v,axis=0),m,(d>0).sum(),(v[:,0]<v[:,2]).sum(),(v[:,1]<v[:,2]).sum(),min(loo),max(loo),int((np.abs(np.median(flip*d,axis=1))>=abs(m)-1e-8).sum()),len(flip)]
def compare(h,group):
 f='6' if h=='reset'else ''
 pairs=[];detail=[]
 for r in data:
  if r['group']!=group:continue
  pick=lambda n:[q for q in rows(n+f)if q['id']==r['id']and (f or int(q['h'])==h)]
  b=pick('bran');a=pick('hycom')
  assert len(b)==len(a)==(60 if f else 1)
  assert [(q['h'],q['stay']) for q in a]==[(q['h'],q['stay'])for q in b]
  z=np.array([[float(u['miss']),float(v['miss']),float(v['stay'])]for u,v in zip(b,a)])
  assert np.isfinite(z).all()
  pairs.append(np.mean(z,axis=0))
  detail.append(dict(id=r['id'],group=group,h=h,bran=round(pairs[-1][0],6),hycom=round(pairs[-1][1],6),stay=round(pairs[-1][2],6)))
 assert len(pairs)==(12 if group=='new'else 2)
 z=scores(np.array(pairs))
 return dict(group=group,h=h,**dict(zip('n bran hycom still diff bran_wins bran_vs_still hycom_vs_still loo_min loo_max extreme total'.split(),np.round(z,6)))),detail
if __name__=='__main__':
 allrows=[];d=[]
 for g in ['new','previous']:
  for h in [6,24,72,240,360,'reset']:
   z,det=compare(h,g);allrows.append(z);d.extend(det)
 save('summary',allrows);save('paired',d)
 for k in ['bran','hycom']:
  print(k,max(float(r['check_m']) for r in rows(k)))
