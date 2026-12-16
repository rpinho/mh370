import json,csv,numpy as np
def load(name):
 with np.load('inputs/'+name+'.npz')as f:return dict(f)
def level(x):return -10*np.log10(np.mean(10**(-x/10)))
def table(file,rows):
 with open(file+'.csv','w')as f:
  w=csv.DictWriter(f,rows[0]);w.writeheader()
  for row in rows:w.writerow({k:round(float(v),6)if isinstance(v,(float,np.floating))else v for k,v in row.items()})
def eq(a,b):
 np.testing.assert_allclose(a,b,rtol=0,atol=1e-5)
def digit(file):return np.genfromtxt(file+'.csv',names=True,delimiter=',')
def read(file):return json.load(open(file+'.json'))
for f in ['5Hz','15Hz']:eq(read('c0a_result')[f]['rms_db'],read('c0a_published')[f]['rms_db'])
out=[]
def save(label,xy,avg):
 for lo,hi in [(5200,5500),(5800,6000),(6000,6400)]+[(x,x+100)for x in range(5200,6500,100)]:
  a,b=[avg(y[(x>=lo)&(x<hi)])for x,y in xy]
  out.append(dict(source=label,start_km=lo,stop_km=hi,aggregation=avg.__name__,deep_db=a,shallow_db=b,delta_db=b-a))
for fname in ['chart','raster']:
 t=digit(fname)
 save(fname,[(v['km'],v['med'])for v in [t[t['angle']==a]for a in (301.61,302.36)]],np.median)
for k,h,n in [('301.61',1100,1),('301.61',1100,2),('301.61',1046,1),('301.6',1100,1)]:
 for func in [np.median,level]:
  save(f'{k}_{h}_{n}',[(v['r']/1000,v['point'])for v in [load(f'result_{b}_{h}_20_{n}')for b in [k,'302.36']]],func)
table('bearings',out)
old=read('c2_c0b_result')['C2']
pub=list(map(json.loads,open('c2.jsonl')))
checks=[]
for f in (5,15,20):
 if f!=20:
  a,b=[level(d['surface'][abs(d['r']-old['r_eval_km']*1e3)<=5000])for d in [load(f'result_legacy{k}_1046_{f}_1')for k in ('301.6','302.36')]]
  eq(b-a,old[str(f)+'Hz']['diff'])
  checks.append(dict(freq=f,metric='v1',km=old['r_eval_km'],deep=a,shallow=b,difference=b-a))
 h=1100 if f==20 else 1046
 for name,km in [('legacy',old['r_eval_km']),('end',6500)]:
  for metric in ['M1','M2']:
   vals=[]
   for ix,k in enumerate(('301.61' if f==20 else '301.6','302.36')):
    u,v=[float(load(f'm2_{k}_{f}_{h}_{flat}')[name+metric])for flat in (0,1)]
    if name=='end'and f!=20:eq(u-v,pub[ix][str(f)]['BL_'+metric])
    vals.append(u-v)
   checks.append(dict(freq=f,metric=metric,km=km,deep=vals[0],shallow=vals[1],difference=vals[1]-vals[0]))
table('metric',checks)
s=[]
def step(label,f,n,x,y,agg,wet=None,windows=((100,300),)):
 for low,high in windows:
  a=(x>=-high)&(x<=-low);b=(x>=low)&(x<=high)
  valid=wet if wet is not None else np.ones_like(a)
  i=agg(y[a&valid]);j=agg(y[b&valid])
  s.append(dict(case=label,freq=f,grid=n,inner=low,outer=high,aggregation=agg.__name__,before=i,after=j,step=j-i,dry_before=int(sum(a&~valid)),dry_after=int(sum(b&~valid))))
 return j-i
for a,h,f,n in [('rev',845,5,1),('rev',845,15,1),('rev',845,7,1),('fwd',500,7,1),('rev',800,7,1),('fwd',500,7,2)]:
 u,v=[load(f'profile_{a}_{h}_{f}_{n}_{i}')for i in (0,1)]
 y=step(a+str(h)+'_M2',f,n,u['center']/1000,u['m']-v['m'],np.mean)
 if f!=7:eq(y,read('c5_result')[str(f)+'Hz']['step_dB'])
windows=[(100,300),(50,150),(200,400)]
for n in (1,2):
 z=load('slice_'+str(n))
 for dep in ['800','1500']:
  for agg in [np.median,level]:
   step('fwd500_'+dep,7,n,z['x']/1e3,z['p'+dep],agg,z['bottom']>z['z'+dep],windows)
t=digit('rise')
for c in [2703.85,2653.85,2753.85]:
 step('rise_'+str(c),7,0,t['km']-c,t['med'],np.median,windows=windows)
table('rise_steps',s)
d={(v['arc_lat'],v['off_nm'],v['station']):v for v in map(json.loads,open('arc_v2.jsonl'))}
assert len(d)==810
for f in ['5','15']:
 pairs=[(min(d[x,y,k][f]['BL_M2']for k in ['HA01','HA08S']),x,y)for x,y,j in d if j=='HA01']
 assert len(pairs)==405 and all(np.isfinite(q[0]) for q in pairs)
 b,x,y=max(pairs)
 print(f,b,20/b,x,y)
 assert b<20 and x==-32.25
