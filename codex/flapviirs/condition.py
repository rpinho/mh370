from rank import *
data,r=read()
def series(x):
 return np.asarray([stats(q)['mean'] for q in x])
for b in bands:
 xs=np.array([data[f'DAY_2014{j:03}_{b}'] for j in range(1,121)])
 print(b,'days valid, >=10%, >=25%, >=50%',*[sum(coverage(d)>0 and coverage(d)>=t for d in xs) for t in (0,.10,.25,.50)])
 assert set(q['period'] for n,q in r.items() if n.startswith('DAY_'))=={'day'}
 print('mean days through March 6')
 for j in (50,64):
  assert r[f'DAY_2014{j:03}_{b}']['end']<'2014-03-08'
  print(j,stats(xs[j-1]))
 for j in [41,49,57,65,73,81,89,97]:
  s=xs[j-1:j+7];v=data[f'8D_2014{j:03}_{b}']
  q=np.isfinite(s);cnt=q.sum(0)
  m=np.divide(np.nansum(s,axis=0),cnt,out=np.full(v.shape,np.nan),where=cnt>0)
  joint=(cnt>0)&np.isfinite(v)
  print('doy, pixel-first daily mean vs composite, joint fraction, cells with >=2 days',j,round(avg(m),7),round(avg(v),7),round(W[joint].sum()/W.sum(),5),round(W[cnt>=2].sum()/W.sum(),5))
 # Compare the pre-event 2014 high to later March at common locations, same-length windows
 for j in [41,49,57]:
  a=data[f'8D_2014{j:03}_{b}']
  assert r[f'8D_2014{j:03}_{b}']['end']<'2014-03-08'
  for k in [65,81]:
   c=data[f'8D_2014{k:03}_{b}']
   good=np.isfinite(a+c)
   print('periods, overlap, means',j,k,round(W[good].sum()/W.sum(),4),*[round(avg(np.where(good,z,np.nan)),7)for z in (a,c)])
print('units and valid domain',sorted(set(v['units']for v in r.values())),sum(v['outside']for v in r.values()))
for b in bands:
 for q in [41,49,57,65,73,81,89,97]:
  z=[x for x in csv.DictReader(open('ranks.csv')) if x['period']==str(q) and x['band']==b][0]
  assert z['rank']=='1.0000000000' and z['matched_wins']==z['matched_n']=='14'
 assert sum(q['period']=='6-day' for n,q in r.items() if n.endswith(b))==1
assert len(r)==690
