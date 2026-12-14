from coast import *
table=list(csv.DictReader(open('november.csv')))
assert len(table)==184
rg=np.random.default_rng(12916);out=[]
for g,w,t in sorted(set((r['grid'],r['windage'],r['turn'])for r in table)):
 part=[r for r in table if (g,w,t)==(r['grid'],r['windage'],r['turn'])]
 a,b=[[r for r in part if r['site']==s]for s in ['A','SE']]
 assert [r['seed']for r in a]==[r['seed']for r in b]
 ix=rg.integers(len(a),size=(8192,len(a)))
 for k in ['retained','water','center','ever','upper','exit','dry']:
  x=np.array([[float(r[k])for r in rows]for rows in [a,b]])*100
  d=x[0]-x[1];lo,hi=np.quantile(d[ix].mean(1),[.025,.975])
  out.append([g,w,t,k,len(a),*np.round([*x.mean(1),d.mean(),lo,hi],5),sum(d>0),sum(d<0)])
save('late','grid windage angle metric seeds A_pct SE_pct diff low high pos neg',out)
