from math import gcd
import csv,itertools,random
L=45359237
K=100000000
def records(name):
 return list(csv.DictReader(open(name+'.csv')))
def ts(r):
 a,b,c=map(int,r['time'].split(':'))
 return 3600*a+60*b+c
def values(a,key):return [int(r[key]) for r in a]
def interval(g,f,q=40):
 d=[x*L-y*K for x,y in zip(g,f,strict=True)]
 w=q*L+100*K
 lo=max(d)-w/2
 hi=min(d)+w/2
 assert (lo<=hi)==all(abs(x-y)<=w for x,y in itertools.combinations(d,2))
 return (hi-lo)/K
a=records('acars')
e=records('ehm')
g=values(a,'g_lb')
f=values(a,'f_kg')
assert all(ts(y)-ts(x)==300 for x,y in zip(a,a[1:]))
assert [i for i,v in enumerate(values(a,'ft')) if abs(v-35000)<=100]==[4,5]
print('lattice gross, fuel, gross incl EHM',gcd(*g),gcd(*f),gcd(*g,*values(e,'g_lb')))
assert gcd(*g)==gcd(*(v-g[0] for v in g))==40 and gcd(*f)==100
print('delta gross kg, fuel kg, discrepancy kg')
for i,j in itertools.combinations(range(6),2):
 b=(g[i]-g[j])*L/K
 d=f[i]-f[j]
 print(a[i]['time'],a[j]['time'],f'{b:.3f}',d,f'{b-d:+.3f}')
z=[x*L/K-y for x,y in zip(g,f)]
print('inferred Z kg',*[round(i,3) for i in z])
print('Z span, required total kg half-width',round(max(z)-min(z),4),round((max(z)-min(z))/2,4))
for q in (0,10,20,40,100):
 print('gross grid lb, grid fits, common Z interval widths kg (negative for gap), last pair and full series',q,all(x%q==0 for x in g) if q else True,round(interval(g[-2:],f[-2:],q),4),round(interval(g,f,q),4))
assert interval(g[-2:],f[-2:])<0 and interval(g,f)<-30
print('EHM elapsed, gross change lb, flow implied lb, difference lb')
for row in e:
 prev=max((r for r in a if ts(r)<ts(row)),key=ts)
 dt=ts(row)-ts(prev)
 bg=int(prev['g_lb'])-int(row['g_lb'])
 bf=dt*(int(row['L_lbh'])+int(row['R_lbh']))/3600
 print(dt,bg,round(bf,3),round(bg-bf,3))
 assert abs(bg-bf)<40
b=list(csv.reader(open('thresholds.csv')))
for law in ['curve','smooth']:
 t=[float(row[2]) for row in b if row[0]==law]
 assert len(t)==8 and min(t)>20
 print(law,'change per endpoint lb',min(t),max(t),'minimum change to last burn kg',round(2*min(t)*L/K,3))
 for h in (0,30,50):
  adjusted=g[:4]+[g[4]-h,g[5]+h]
  true=[x*L/K-174128 for x in adjusted]
  err=[x-y for x,y in zip(true,f)]
  assert max(map(abs,err))<=100 and all(x>y for x,y in zip(true,true[1:]))
  print(law,h,'lb, max abs fuel difference kg',round(max(map(abs,err)),3),'passes',sum(h>=x for x in t))
rng=random.Random(538107)
for _ in range(4096):
 zero=rng.randrange(170000,180000)
 fuel=[rng.randrange(49000-1000*i,49400-1000*i) for i in range(6)]
 gs=[round((v+zero)*K/(40*L))*40 for v in fuel]
 fs=[round(v/100)*100 for v in fuel]
 shuffled=fs.copy()
 while shuffled==fs:rng.shuffle(shuffled)
 assert interval(gs,fs)>=0
 assert interval(gs,shuffled)<0
 fs[rng.randrange(6)]+=300
 assert interval(gs,fs)<0
print('4096 synthetic consistent, 4096 shuffles and 4096 corrupted pass expected outcomes')
