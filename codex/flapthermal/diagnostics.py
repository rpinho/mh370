from match import *
from collections import Counter
d=read()
for tag in 'AG':
 for rad in (150,):
  raw=[r for r in csv.DictReader(open('coverage.csv')) if r['tag']==tag and r['mode']=='q5' and int(r['radius'])==rad]
  print(tag,'total/seen/no data/rain, passes above 70%',sum(int(z['total']) for z in raw),sum(int(z['seen']) for z in raw),sum(int(z['missing']) for z in raw),sum(int(z['rain']) for z in raw),sum(int(z['seen'])>=.7*int(z['total']) for z in raw))
  paired=[]
  for a in d:
   if a[0]!=tag:continue
   b=(tag,a[1]+3,a[2])
   if b not in d:continue
   z,w=use(d[a],'q5'),use(d[b],'q5')
   m=(D<=rad)&np.isfinite(z+w)
   if m.sum()<40:continue
   x,y=X[m],Y[m]
   p,r=plane(z[m],x,y);q,s=plane(w[m],x,y)
   norm=np.hypot(*p[1:]);base=100*(p[0]-q[0])/norm
   # apparent unsigned displacement of front from a uniform 0.2 degree thermal change
   equiv=20/norm
   paired.append([a[1],a[2],m.sum(),p[0],q[0],norm,base,equiv,np.corrcoef(r,s)[0,1]])
  print('day slot n T0 T3 gradient false-front-km heating-equiv-km residual-r')
  print(np.round(paired,3))
  print('median gradient thermal stress',np.round(np.median(paired,axis=0),3))
  assert len(paired)==(8 if tag=='A' else 7)
  for full in (True,False):
   for row in csv.DictReader(open('pairs.csv')):
    if row['tag']!=tag or row['radius']!='150' or row['mode']!='q5' or row['tol']!='2' or row['lag']!='3':continue
    assert row['reason']!='pass'
    if row['reason']=='overlap':continue
    x=int(row['ix']);y=int(row['iy']);day=int(row['start']);k=int(row['slot'])
    a,b=[use(d[tag,day+l,k],'q5') for l in (0,3)]
    aa=[];bb=[]
    for i,j in zip(*np.where(D<=150)):
     if np.isfinite(a[i,j]+b[i+y,j+x]) and (full or np.isfinite(b[i,j])):
      aa.append(a[i,j]);bb.append(b[i+y,j+x])
    assert abs(np.corrcoef(aa,bb)[0,1]-float(row['peak' if full else 'shift']))<=6e-8
print('explicit pair correlations independently matched')
