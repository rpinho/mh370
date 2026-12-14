from selectgdp import *
import numpy as np,sqlite3,math
from score import win
def audit():
 conn=sqlite3.connect(':memory:')
 def table(n,rows):
  keys=','.join(rows[0])
  conn.execute('CREATE TABLE '+n+' ('+keys+')')
  conn.executemany('INSERT INTO '+n+' VALUES ('+','.join('?'for _ in rows[0])+')',[tuple(r.values())for r in rows])
 def sql(s,args=()):return conn.execute(s,args).fetchall()
 starts=sum([read(f'buoys/{date}.csv')[1:]for date in DAYS],[])
 table('raw',starts);table('old',read('prior.csv'))
 newset=sql('''SELECT ID, substr(min(time),1,10) FROM raw LEFT JOIN old USING (ID)
 WHERE old.source IS NULL AND longitude+0 BETWEEN 40 AND 105 AND latitude+0 BETWEEN -42 AND -5
 AND deploy_date>'1970-01-01T00:00:00Z' AND deploy_date<=drogue_lost_date AND drogue_lost_date<=time GROUP BY ID''')
 assert sorted(newset)==sorted((q['id'],q['day'])for q in read('starts.csv')if q['first']=='1' and q['group']=='new')
 assert len(newset)==40
 print('Independent SQL launch IDs',len(newset))
 table('obs',read('endpoints.csv'))
 table('traj',read('paths.csv'))
 def hav(lon,lat,x,y):
  a,b,c,d=np.radians(list(map(float,[lon,lat,x,y])))
  return 12742.0176*np.arcsin(np.sqrt(np.sin((b-d)/2)**2+np.cos(b)*np.cos(d)*np.sin((a-c)/2)**2))
 conn.create_function('spherical',4,hav)
 table('subset',[dict(id=id,day=day)for id,day in newset])
 q=sql('''SELECT id,day,days,model,axis,sign,spherical(lon,lat,obs.x,obs.y) FROM traj JOIN subset USING(id,day)
 JOIN obs USING(id,day) WHERE obs.duration=traj.days AND h='0.25' AND stop='0' AND valid='1' AND model IN ('0','1','2')''')
 distances={(id,day,d,m,v,int(j)):s for id,day,d,m,v,j,s in q}
 cases=[q for q in read('cases.csv')if q['first']=='1'and q['group']=='new'and int(q['model'])<3 and q['h']=='0.25']
 total=diff=0
 for r in cases:
  k=r['id'],r['day'],r['days'],r['model']
  t=distances.get((*k,'actual',0));assert (t is None)==np.isnan(float(r['error']))
  if t is None:continue
  assert abs(float(r['error'])/t-1)<.006
  for a in read('axes.csv'):
   for sign,side in [(-1,'m'),(1,'p')]:
    val=float(r[a['label']+side])
    b=distances.get((*k,a['label'],sign))
    assert (b is None)==np.isnan(val)
    if b is None:continue
    total+=1;diff+=int(win(t,b)!=val)
 print('Spherical comparison decisions / changes',total,diff)
 assert diff<total*.01
 rows=[]
 for d in [30,90]:
  for axis in read('axes.csv'):
   aa=axis['label']
   for model in range(3):
    rr=sql('''WITH z as (SELECT traj.id,day,model, axis,sign,lon,lat,obs.x AS a,obs.y AS b FROM traj JOIN subset USING(id,day)
     JOIN obs USING(id,day) WHERE obs.duration=traj.days AND days=? AND h='0.25' AND stop='0' AND valid='1'
     AND model IN ('0','1','2') AND axis IN ('actual',?)), eligible as(SELECT id FROM z GROUP BY id HAVING count(*)=9)
     SELECT id,sign,spherical(lon,lat,a,b) FROM z JOIN eligible USING(id) WHERE model=?''',(str(d),aa,str(model)))
    a={(u,int(j)):v for u,j,v in rr}
    n=len(a)//3
    wins=sum(win(a[u,0],a[u,j]) for u,j in a if j)/2
    record=next(z for z in read('rank.csv')if z['profile']=='new' and float(z['h'])==.25 and z['d']==str(d)and z['axis']==aa and z['model']==str(model))
    assert int(record['valid'])==n
    rows.append(dict(days=d,axis=aa,model=model,n=n,spherical=wins,ellipsoid=record['right']))
 save('geo.csv',rows)
 rng=np.random.default_rng(214);n=8192
 x,y=rng.uniform(0,50,n),rng.uniform(50,100,n)
 assert all(win(a,b)==1 and win(b,a)==0 and win(a,a)==.5 for a,b in zip(x,y))
 flip=rng.permutation(np.arange(n))%2
 assert sum(win(a,b)if s else win(b,a)for a,b,s in zip(x,y,flip))==n/2
 print('Ordered, reversed, tied and balanced shuffled decisions',n)
def aliases():
 q=read('wide.csv')
 seen={};remove=set()
 for r in q:
  k=tuple(r[z]for z in ['day','x','y','x30','y30','x90','y90'])
  if k in seen:
   remove.add(r['id']);print('same three positions',r['id'],seen[k])
  seen[k]=r['id']
 assert remove=={'300234060655200'}
 assert not any(r['id']in remove for r in read('starts.csv'))
 matches=[]
 for f in sorted(Path('buoys').glob('*.csv')):
  seen={}
  for z in read(f)[1:]:
   k=z['longitude'],z['latitude']
   if k in seen:matches.append(dict(date=f.stem,x=k[0],y=k[1],id1=seen[k],id2=z['ID']))
   seen[k]=z['ID']
 save('duplicates.csv',matches)
 for day in ['30','90']:
  sub=[z for z in read('full.csv')if z['id'] not in remove and z['days']==day and z['valid']=='1']
  print('deduplicated wide',day,len(sub),sum(float(z['km2'])<float(z['km1'])for z in sub))
  sub=[z for z in read('pairdata.csv')if z['days']==day and z['valid']=='1'and not (remove&{z['id1'],z['id2']})]
  for bin in ['0','1','2']:
   rows=[z for z in sub if z['bin']==bin]
   print('deduplicated',day,bin,len(rows),[sum(float(z[f'correct{k}'])for z in rows)for k in range(4)])
if __name__=='__main__':audit();aliases()
