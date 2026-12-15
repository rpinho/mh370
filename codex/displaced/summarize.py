from move import *
rows=w.e.read('displaced.csv')
assert len(rows)==2049
for r,p in zip(rows,sample()):
 assert all(abs(float(r[k])-v)<1e-6 for k,v in zip(('i','x','y','angle','r'),p))
cols=['R1_tas','R1_mach','R2_tas','R2_mach']
def table(n,k):
 return np.array([[float(r[f'{c}_{n}_{k}'])for c in cols]for r in rows])
base=w.e.read(w.root/'lightwind'/'wind.csv')
def values(k):
 return np.array([float(next(r for r in base if r['n']=='960' and r['lat']=='-37.75' and r['weather']+'_'+r['kind']==c)[k])for c in cols])
for k in ['max_delay','sq','max_freq','control']:
 a,b=table(120,k),table(480,k)
 print(k,'difference',abs(a-b).max(),'base',abs(b[0]-values(k)).max())
 assert abs(b[0]-values(k)).max()<.002
 if k=='max_delay':assert abs(a-b).max()<.1
for n in (120,480):
 m,s,f=map(lambda k:table(n,k),('max_delay','sq','max_freq'))
 def score(t):
  print(t[1:].sum(axis=0),t[1:].all(axis=1).sum())
 print(n,'center',m[0],s[0],f[0])
 score(m<=58)
 score(m<=m[0])
 score(s<=s[0])
 score((m<=m[0])&(s<=s[0]))
 score((m<=m[0])&(s<=s[0])&(f<=f[0]))
 print('all under 29',sum((m[1:]<=29).all(axis=1)))
 print('best minimax',m.max(axis=1).min())
 j=np.argmin(m.max(axis=1))
 print(j,rows[j]['r'],rows[j]['angle'],m[j],s[j],f[j])
print('classification flips',np.sum((table(120,'max_delay')<=58)!=(table(480,'max_delay')<=58)))
