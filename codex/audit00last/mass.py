from link import offsets
from adaptive import *
def run():
 locked=read('shared');a=read('earlier')
 bounds=[q for q in a if q['id']==433 and q['height'] in ('R1','R2')and q['form']=='pair' and q['tau']==40]
 low=max(q['early_late_lo_us'] for q in bounds);high=min(q['early_late_hi_us'] for q in bounds)
 assert len(bounds)==2 and all(q['joint_lo_hz']<=0<=q['joint_hi_hz'] for q in bounds)
 fixed=[];broad=[];together=[]
 for drag in ['reference','alternative','study8']:
  pair=[]
  for src in read('exhaust'):
   if src['id']!=433:continue
   s=src|dict(mass=174900.,drag=drag)
   z=batch(s,dt=.5)
   k,t,c,w=hits(z,.5)
   valid=k.copy();valid[:]=False
   for j in np.flatnonzero(t):
    l,h=offsets(dict(b0=z['b0'][j],b1=z['b1'][j]))
    valid[j]=max(l,low)<=min(h,high)
   counts0=counts(s,z)
   broad.append(dict(drag=drag,**counts0,steady_link=sum(c&valid),paired_link=sum(w&valid)))
   pair.append({i:{key:v[i]for key,v in z.items()}for i in np.flatnonzero(valid&(c|w))})
   print(drag,s['w'],sum(c&valid),sum(w&valid),flush=True)
   for g in locked:
    j=int(g['i'])
    v=independent(s,j)
    l,h=offsets(v);f=max(abs(v['f0']+g['req']-182),abs(v['f1']+g['ack']+2))
    if z['kin'][j]:assert abs(z['f1'][j]-v['f1'])<.1
    fixed.append(dict(drag=drag,**v,low=max(l,low),high=min(h,high),delta_hz=f,req=g['req'],ack=g['ack'],passed=int(v['kin'] and f<=6.5 and max(l,low)<=min(h,high))))
  for i in sorted(set(pair[0])&set(pair[1])):
   g=[v[i]for v in pair]
   l=max(low,*[offsets(v)[0]for v in g]);h=min(high,*[offsets(v)[1]for v in g])
   if l>h:continue
   from common import feasible
   for warm in [0,1]:
    if feasible(g,warm)<=6.5:together.append(dict(drag=drag,i=i,low=l,high=h,warm=warm))
 wr('drag_fixed',fixed);wr('drag_grid',broad);wr('drag_common',together)
if __name__=='__main__':run()
