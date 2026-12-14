from flow import *
from itertools import combinations
from score import distance,win
def prep():
 prior={q['ID']for q in read('prior.csv')};seen=set()
 original={q['id']for q in read('starts.csv')if q['group']=='new'}
 overlap={q['ID']for q in read('extra.csv')}
 other={q['id']for q in read('starts.csv')if q['group']!='new'}
 out=[]
 for date in DAYS:
  def get(d):return {q['ID']:q for q in read('buoys/'+str(date+dt.timedelta(days=d))+'.csv')[1:]}
  z=get(0);last={d:get(d)for d in [30,90]}
  for ID,q in z.items():
   if ID in seen or not ('1970-01-01T00:00:00Z'<q['deploy_date']<=q['drogue_lost_date']<=q['time']):continue
   x,y=map(float,[q['longitude'],q['latitude']])
   if not (35<=x<=117 and -46<=y<=0):continue
   seen.add(ID)
   label='primary' if ID in original else ('earlier' if ID in prior|overlap|other else 'fringe')
   row=dict(id=ID,day=str(date),x=x,y=y,category=label,strict=int(ID not in prior|overlap|other),local=int(80<=x<=105 and -42<=y<=-28))
   for d,v in last.items():
    a=v.get(ID)
    if a: assert a['WMO']==q['WMO'] and a['deploy_date']==q['deploy_date']
    row['x'+str(d)]=float(a['longitude'])if a else np.nan
    row['y'+str(d)]=float(a['latitude'])if a else np.nan
   out.append(row)
 save('wide.csv',out)
 return out
def run():
 items=prep();grids=load();pairs=[];scores=[]
 for day in DAYS:
  starts=[q for q in items if q['day']==str(day)]
  p=np.array([[r['x'],r['y']]for r in starts])
  m=np.repeat(np.arange(3),len(p));pred=integrate(grids,(day-epoch).days,m,np.tile(p,(3,1)))
  for d,(q,stop) in pred.items():
   obs=np.array([[r['x'+str(d)],r['y'+str(d)]]for r in starts])
   q=q.reshape((3,len(p),2))
   ok=~stop.reshape(3,len(p)).any(0)&np.isfinite(obs[:,0])
   for i,row in enumerate(starts):
    scores.append(dict(day=str(day),id=row['id'],category=row['category'],local=row['local'],strict=row['strict'],days=d,known=int(np.isfinite(obs[i,0])),valid=int(ok[i]),**{f'km{k}':distance(q[k,i],obs[i])if ok[i]else np.nan for k in range(3)}))
   for i,j in combinations(range(len(p)),2):
    gap=distance(p[i],p[j])
    if gap>800:continue
    both=ok[i]&ok[j]
    row=dict(day=str(day),id1=starts[i]['id'],id2=starts[j]['id'],days=d,gap=gap,bin=0 if gap<30 else (1 if gap<=250 else 2),strict=min(starts[i]['strict'],starts[j]['strict']),valid=int(both))
    for k in range(4):
     v=p if k==3 else q[k]
     good=distance(v[i],obs[i])+distance(v[j],obs[j]);bad=distance(v[i],obs[j])+distance(v[j],obs[i])
     row['correct'+str(k)]=win(good,bad)if both else np.nan
    pairs.append(row)
 save('pairdata.csv',pairs);save('full.csv',scores)
 groups=[];paired=[]
 for d in [30,90]:
  for group in ['all','primary','earlier','fringe','local','strict']:
   v=[z for z in scores if z['days']==d and (group=='all' or z['category']==group or z.get(group)==1)]
   r=[z for z in v if z['valid']]
   if not r:continue
   e=np.array([[z['km'+str(k)]for z in r]for k in range(3)])
   groups.append(dict(d=d,group=group,n=len(v),observed=sum(q['known'] for q in v),valid=len(r),wave_wind_wins=sum(e[2]<e[1]),gain=np.median(e[1]-e[2]),current=np.median(e[0]),wind=np.median(e[1]),wave=np.median(e[2])))
  for b in [0,1,2]:
   for strict in [0,1]:
    v=[z for z in pairs if z['days']==d and z['bin']==b and z['strict']>=strict]
    r=[z for z in v if z['valid']]
    paired.append(dict(d=d,bin=b,strict=strict,n=len(v),common=len(r),unique=len({z[k]for z in r for k in ['id1','id2']}),dates=len({z['day']for z in r}),**{k:sum(z['correct'+str(j)]for z in r)for j,k in enumerate(['current','wind','wave','static'])}))
 save('widescore.csv',groups);save('pairs.csv',paired)
if __name__=='__main__':run()
