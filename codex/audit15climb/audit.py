from counts import *
import atmosphere
def run():
 atmosphere.run()
 a=read('durations'); b=read('boundary'); c=read('individual')
 assert len(a)==675 and len(b)==314 and len(c)==293
 out=[]
 for label,data,fil in [('best60',a,60),('best30',a,30),('slow60',b,60),('slow30',b,30),('individual58',c,58)]:
  z=[q for q in data if q.get('limit',fil)==fil]
  k=[q for q in z if q.get('passes',1) and q['rms26']<=fil and q['peak7']<=43 and q['bank']<=25 and max(q['call'],q['later'])<=(6 if fil==30 else 12)]
  if fil==58:assert all(max(abs(q['arc'+str(j)])for j in range(5))<=58 for q in k)
  out.append(dict(label=label,attempted=len(z),solver=sum(q.get('solver',1)for q in z),all4=len(k),solver_and_all4=sum(q.get('solver',1)for q in k),polar500=sum(q['polar500']>=0 for q in k),polar=sum(q['polar']>=0 for q in k),curve=sum(q['curve']>=0 for q in k),max_polar500=max((q['polar500']for q in k),default=None),max_curve=max((q['curve']for q in k),default=None)))
 assert [x['all4']for x in out]==[1,0,273,6,116]
 assert [x['polar500']for x in out]==[0,0,4,0,0]
 assert all(x['curve']==0 for x in out)
 wr('outcomes',out)
 cases=read('checks');assert len(cases)==10 and len(read('calls80'))==800
 for q in cases:
  assert q['us']<.0001 and q['hz']<1e-6 and abs(q['forward'])<.01
  assert max(abs(q[k])for k in ['delta_polar','delta_curve'])<.1
  assert q['rms26']<q['limit'] and q['peak7']<43 and q['bank']<25
 assert sum(q['all80']<=7 and q['limit']==60 for q in cases)==3
 for f in ['primary','linked']:
  z=read(f);assert len(z)==36
  for i in range(0,36,2):assert z[i+1]['rms26']<=z[i]['rms26']+.05
 w=read('weather')
 assert len(w)==54
 for x,y in zip(w[:18],w[18:36]):
  assert abs(x['polar500']-y['polar500'])<.02 and x['id']==y['id']
 assert all(x['peak7']>43 for x in w if x['limit']==60 and x['weather']=='R2')
 print('Audit passed')
if __name__=='__main__':run()
