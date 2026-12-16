from common import *
def audit():
 from scipy.optimize import linprog
 assert [q.split()[-2:] for q in open('raw.txt').read().strip().splitlines()[-2:]]==[['182','23000'],['-2','49660']]
 data=read('combined')
 assert min(abs(x['delta_f1'])for x in data)>15
 assert all(v['old_locked']<=.5 and v['new_locked']>.5 and v['shared_score']>.5 for v in data)
 # Explicit linear programs for the minimum joint receiver residual.
 rng=np.random.default_rng(370)
 for n in [2,4]:
  for _ in range(128):
   r,g=rng.uniform(-50,150,(2,n))
   A=np.array([[1,-1,0],[-1,1,0]]+[[k,0,-1]for k in (1,-1)for _ in r]+[[0,k,-1]for k in (1,-1)for _ in g])
   b=np.r_[6,0,r,-r,g,-g]
   ref=linprog([0,0,1],A,b,bounds=[(17,136),(17,130),(0,None)])
   assert ref.success and abs(ref.fun-feasible([{'f0':182-a,'f1':-2-b}for a,b in zip(r,g)],True))<1e-7
 # Check the transferred full matches by the independent integrator.
 v=read('adaptive');stats=[]
 for s in read('initial'):
  rows=[q for q in v if q['id']==s['id']and q['w']==s['w']and q['sec']==120]
  items={r['i']:r for r in rows};q=dict(id=s['id'],w=s['w'],tested=len(rows),removed=sum(not r['kin'] for r in rows))
  for name in ['zero','paired']:
   a=[r for r in read('locked')if r['id']==s['id']and r['w']==s['w'] and r['mode']==name and r['full']]
   def passed(x):
    u=items[x['i']]
    return u['kin'] and u['lim']<=1 and max(abs(u['f0']+x['req']-182),abs(u['f1']+x['ack']+2))<=13
   q[name]=sum(passed(x)for x in a)
   assert q[name]==len(a)
  stats.append(q)
 wr('confirmed',stats)
 assert len(v)==365 and sum(not r['kin']for r in v)==24
 assert all(q['kin'] and q['passed']==int(q['drag']=='reference') for q in read('drag_fixed'))
 assert len(read('shared'))==len(read('drag_common'))==6
 assert {q['i'] for q in read('shared')}=={q['i'] for q in read('drag_common')}
 print('verified')
if __name__=='__main__':audit()
