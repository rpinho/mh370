from selectgdp import read,save,DAYS
import numpy as np
def run():
 samples=[r for r in read('cases.csv')if r['group']=='new' and r['first']=='1'and r['h']=='0.25'and r['days']=='90' and int(r['model'])<3]
 z={q['id']:{} for q in samples}
 for q in samples:z[q['id']][int(q['model'])]=q
 assert len(z)==40 and all(len(g)==3 for g in z.values())
 rng=np.random.default_rng(4455)
 rows=[]
 for key in ['error','angle','A_SE','C5_C7']:
  arr=np.array([[float(q[i][key])for i in range(3)]for q in z.values()])
  ok=np.isfinite(arr).all(1)
  byday=np.array([q[0]['day'] for q in z.values()])[ok]
  n=int(sum(ok))
  for m in [0,1]:
   g=(arr[ok,m]-arr[ok,2])*(1 if key in ['error','angle']else -1)
   pre=next(q for q in read('gain.csv')if q['profile']=='new' and q['h']=='0.25'and q['d']=='90'and q['score']==key and q['ref']==str(m))
   calc=np.median if key in ['error','angle']else np.mean
   assert abs(float(pre['gain'])-calc(g))<1.e-9 and sum(g>0)==int(pre['wins'])
   v=np.array([calc(g[byday==d])for d in np.unique(byday)])
   # Exact resampling of five entire observation-date clusters.
   from itertools import product
   starts=[g[byday==d]for d in np.unique(byday)]
   dist=[calc(np.concatenate([starts[i]for i in idx]))for idx in product(range(len(v)),repeat=len(v))]
   # Exact paired sign flips when n<=20.
   signs=((np.arange(2**n,dtype=np.int32)[:,None]>>np.arange(n,dtype=np.int32))&1)*2-1
   null=calc(signs*g,axis=1)
   rows.append(dict(key=key,ref=m,n=n,gain=calc(g),dates=len(v),date_wins=sum(v>0),date_boot_low=np.quantile(dist,.025),date_boot_high=np.quantile(dist,.975),paired_sign_tail=np.mean(null>=calc(g)-1e-10)))
 save('reliability.csv',rows)
if __name__=='__main__':run()
