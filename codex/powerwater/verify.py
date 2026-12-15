from ocean import *
from pyproj import Geod
geo=Geod(ellps='WGS84')
def delta(a,b):return geo.inv(*map(float,[a['lon'],a['lat'],b['lon'],b['lat']]))[2]
data=starts()
a=list(csv.DictReader(open('flight.csv')))
b=list(csv.DictReader(open('mapped.csv')))
assert len(a)==195 and len(b)==105
assert all(int(q[k])==136 for k in ['display_1km','dt_vector_1km','atsb_1km'] for q in b)
assert all(int(q[k]) for k in ['display','dt_vector','atsb']for q in b)
def modes(rows):
 return {i:{q['mode']:q for q in rows if int(q['i'])==i}for i in {int(q['i'])for q in rows}}
def stats(g):
 D=np.array([delta(q['left'],q['right']) for q in g.values() if {'left','right'}<=set(q)])
 print('pairs',len(D),'range km',np.round([min(D)/1e3,max(D)/1e3],3))
stats(modes(b));stats(modes(list(csv.DictReader((base/'terminalfootprint/mapped.csv').open()))))
print('seconds',min(float(q['time'])for q in b),max(float(q['time'])for q in b))
assert min(float(q['time'])for q in b)>89
from scipy.integrate import solve_ivp
def tighter(*args,**kw):
 kw.update(rtol=5.e-10,atol=1.e-10,max_step=1.)
 return solve_ivp(*args,**kw)
s.solve_ivp=tighter
dist=[]
for r in a[::11]:
 i=int(r['i']);other=s.direct((i,data[i],r['mode']))
 assert int(r['passed'])==other['passed']
 dist.append(delta(other,r))
print('tighter',len(dist),'max distance in m',max(dist))
assert max(dist)<2
