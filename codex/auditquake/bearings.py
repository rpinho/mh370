from compare import *
from scipy.optimize import minimize_scalar
s=json.load(open('stations.json'))['HA08S']; y,x,h=sill(e)
az,_,R=G.inv(s['lon'],s['lat'],x,y)
def p(t):return G.fwd(s['lon'],s['lat'],az,t)[:2]
def d(j,t):return G.inv(*p(t),j['lon'],j['lat'])[2]
def edge(j):
 t=minimize_scalar(lambda rr:d(j,rr),bounds=(0,float(e['dist'])),method='bounded')
 return dict(id=j['id'],lat=j['lat'],lon=j['lon'],angle=abs(j['az']-az),closest_km=t.fun/1e3,dist_source_sill=G.inv(j['lon'],j['lat'],x,y)[2]/1e3,along_remaining_km=(R-t.x)/1000,m2_5=j['5']['BL_M2'],m2_15=j['15']['BL_M2'])
rr=sorted([edge(j)for j in map(json.loads,open('arc_v2.jsonl'))if j['station']=='HA08S'],key=lambda q:q['closest_km'])
assert len(rr)==405
print('closest',rr[0],min(rr,key=lambda a:a['dist_source_sill']),R)
print('central',[q for q in rr if q['id']=='arc_-30.25_+0_HA08S'])
with open('bearings.csv','w')as f:
 w=csv.DictWriter(f,list(rr[0]));w.writeheader();w.writerows(rr)
