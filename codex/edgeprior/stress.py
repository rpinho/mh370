from geometry import *
from sim import *
w=[p for p in read('offsets')if p['selected']=='1']
for h in (H,0):
 b=[]
 for r in w:
  x,y=float(r['x']),float(r['y'])
  b.append(18400-brentq(lambda t:arc(x,y,h,t)+25,18000,18400))
 print('earlier delay by us for -25 NM offset',h,min(b),max(b))
for k in [0,11,21]:
 q=[a for a in read('proxy')if int(a['k'])==k and int(a['hold_s'])>=93 and float(a['min_proxy'])>.2]
 print('93 s rightward proxy, k',k,'count',len(q),'cases',sorted(set(int(a['case'])for a in q)))
 for key in ['kt','at_31']:
  print(key,*[round(fn(float(r[key]) for r in q),2)for fn in [min,max]])
 print('min TAS m/s if 5.6 deg and no vertical wind at +31s',round(min(float(r['at_31']) for r in q)*ft/60/np.sin(np.deg2rad(5.6)),2))
z=zipfile.ZipFile('boeing.zip')
for lag in [7,8,9]:
 for width in [1,2,4]:
  all_=[]
  for name in z.namelist():
   t,x,y,h=np.loadtxt(z.open(name),delimiter=',',skiprows=1).T
   u,v=slopes(h,width)
   eligible=pairs(u,v,lag)
   all_.extend(t[-1]-u[lag:][eligible])
  print(lag,width,len(all_),max(all_))
  assert max(all_)<=159
