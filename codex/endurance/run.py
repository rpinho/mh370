import audit as A
from math import sqrt,log
from pathlib import Path
from statistics import mean
import csv,random,datetime
k=A.K
def sonic(T):return sqrt(1.4*A.R*T)/k
def implied(v,m):return (v*k/m)**2/(1.4*A.R)
def pressure(f):return 1013.25*(A.temp(f)/288.15)**(A.G/(.0065*A.R))
def weather(product):
 s=Path(product+'.txt').read_text().replace('uwnd.', 'air.').replace('vwnd.', 'air.')
 def axis(key):return [float(x) for x in s.split('air.'+key+'[')[1].splitlines()[1].split(',')]
 levels=axis('level');lat=axis('lat');lon=axis('lon')
 assert levels==[400,300,250,200] and len(lat)==4 and len(lon)==7
 assert [datetime.datetime(1800,1,1)+datetime.timedelta(hours=t) for t in axis('time')]==[datetime.datetime(2014,3,7,12)+datetime.timedelta(hours=6*h) for h in range(3)]
 D={}
 for l in s.splitlines():
  if not l.startswith('['):continue
  head,*data=l.split(',')
  ti,p,j=map(int,head[1:-1].split(']['))
  for x,z in zip(lon,data,strict=True):D[ti,levels[p],lat[j],x]=float(z)
 assert len(D)==336
 def t(fl,ti,y,x):
  P=pressure(fl)
  lo,hi=next((l,h) for h,l in zip(levels,levels[1:]) if l<P<h)
  w=log(P/lo)/log(hi/lo)
  return D[ti,lo,y,x]*(1-w)+D[ti,hi,y,x]*w
 return t
def controls():
 r=random.Random(31717)
 tests=[]
 for j in range(4096):
  T=r.uniform(210,260);V=r.uniform(425,525);wind=r.uniform(-25,25)
  M=V/sonic(T)
  assert abs(implied(V,M)-T)<1.e-10
  assert abs(M*sonic(A.temp(300))-V*sqrt(A.temp(300)/T))<1.e-10
  tests.append((V+wind,wind,M,T))
 assert not any(abs(implied(gs-w,wrong)-T)<1e-8 for (gs,w,M,T),(_,_,wrong,_) in zip(tests,tests[1:]+tests[:1]))
 print('round trips 4096, false matches among 4096 shuffled 0')
controls()
rows=[tuple(map(float,r.values())) for r in A.read('radar')]
wind=[14,19,13,14,9];dist=[175.3,11.1,282,173.5,46.4]
dt4=(20*60+53)/3600
for j,(_,h,f,v,m,_,_) in enumerate(rows):
 print('segment',j+1,'P, ISA T, inferred T, implied GS, distance/time, temp required to bring TAS to 500kt-equivalent',*[round(a,3) for a in [pressure(f),A.temp(f),implied(v,m),v+wind[j],dist[j]/h,A.temp(f)*(v/500)**2]])
print('clock-derived segment 4 GS, along-track TAS',dist[3]/dt4,dist[3]/dt4-wind[3])
def model(law,mode,temps):
 parts=[]
 for j,(_,h,fl,v,m,_,_) in enumerate(rows):
  T=temps[j]
  if mode=='clock' and j==3:v=dist[3]/dt4-wind[3];h=dt4
  equiv=m*sonic(A.temp(fl)) if mode=='mach' else v*sqrt(A.temp(fl)/T)
  parts.append((h,A.coeff(law,fl,equiv,sqrt(T/A.temp(fl)))))
 def stock(s):
  x=43800+A.Z
  for h,c in parts:x=A.advance(x,s,h,c)
  return x-A.Z
 val=A.solve(lambda s:stock(s)-A.F)
 boeing=next(float(a['scale']) for a in A.read('anchors') if a['method']==law and a['source']=='Boeing')
 limits=[float(a['root']) for a in A.read('roots') if a['initial']=='fixed' and a['law']==law and int(a['overhead'])==0]
 assert len(limits)==8
 return round(val,7),sum(x>=val for x in limits),round(stock(boeing)-A.F,1)
with open('output.csv','w') as f:
 writer=csv.writer(f,lineterminator='\n')
 writer.writerow('weather statistic speed cubic_scale cubic_pass cubic_stock_change smooth_scale smooth_pass smooth_stock_change'.split())
 for product in ['ISA','ncep.reanalysis','ncep.reanalysis2']:
  if product=='ISA':
   temp=[A.temp(f) for _,_,f,*_ in rows]
   for law in ['curve','smooth']:assert model(law,'tas',temp)[-1]==0
   writer.writerow([product,'base','tas',*model('curve','tas',temp),*model('smooth','tas',temp)])
   continue
  t=weather(product)
  centers=[(5,105),(7.5,105),(5,102.5),(5,97.5),(7.5,95)]
  d=[t(f,1,*x) for (_,_,f,*_),x in zip(rows,centers)]
  print(product,'FL350 17:06:43 approx 5N 102.5E',round((53.28333*t(350,0,5,102.5)+306.71667*t(350,1,5,102.5))/360-273.15,3))
  for (i,west) in [(2,100),(3,95)]:
   v=rows[i][3]
   vals=[t(300,1,y,x) for y in (5,7.5) for x in (west,west+2.5,west+5)]
   print(product,i+1,'T K, equivalent knots, Mach',*[round(a,4) for a in (min(vals),max(vals),v*sqrt(A.temp(300)/max(vals)),v*sqrt(A.temp(300)/min(vals)),v/sonic(max(vals)),v/sonic(min(vals)))])
  for ti in range(3):
   allT=[t(300,ti,y,x) for y in (2.5,5,7.5,10) for x in [92.5,95,97.5,100,102.5,105,107.5]]
   equiv=[510*sqrt(A.temp(300)/x) for x in allT]
   print('box',ti,round(min(allT),3),round(max(allT),3),round(min(equiv),3),round(max(equiv),3),sum(x<=500 for x in equiv),'of 28')
  for stat in ['center','cold','warm']:
   vals=d if stat=='center' else [(min if stat=='cold' else max)(t(f,1,y,x) for y in [2.5,5,7.5,10] for x in [92.5,95,97.5,100,102.5,105,107.5]) for _,_,f,*_ in rows]
   for mode in ['tas','mach','clock']:
    writer.writerow([product,stat,mode,*model('curve',mode,vals),*model('smooth',mode,vals)])
# Post hoc Mach comparison after seeing warm temperatures at FL300.
for product in ['ncep.reanalysis','ncep.reanalysis2']:
 t=weather(product)
 corner=[510/sonic(t(350,1,y,x)) for y in [5,7.5] for x in [100,102.5,105]]
 region=[510/sonic(t(350,1,y,x)) for y in [2.5,5,7.5,10] for x in [92.5,95,97.5,100,102.5,105,107.5]]
 print(product,'FL350 Mach 510 on ISA',round(510/sonic(A.temp(350)),5),'vs peninsula',round(min(corner),5),round(max(corner),5),'vs region',round(min(region),5),round(max(region),5))
 assert max(corner)<.870<510/sonic(A.temp(350))
from math import sin,cos,hypot,radians
for product in ['ncep.reanalysis','ncep.reanalysis2']:
 t,u,v=[weather(product+ex) for ex in ['','.uwnd','.vwnd']]
 for fl in [300,350]:
  for tr in [225,240,255,270]:
   a=radians(tr)
   vs=[]
   for y in [5,7.5]:
    for x in [100,102.5,105]:
     speed=hypot(523*sin(a)-u(fl,1,y,x)/k,523*cos(a)-v(fl,1,y,x)/k)
     vs.append(speed/sonic(t(fl,1,y,x)))
   print(product,fl,tr,round(min(vs),5),round(max(vs),5),sum(z>.87 for z in vs),'over .87 out of 6')
