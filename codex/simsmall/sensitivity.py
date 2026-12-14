from links import *
def run():
 rng=np.random.default_rng(47682)
 for q in read('pairs'):
  if q['n']=='C6':continue
  n=4096
  jitter=rng.uniform(-180,180,n)
  ua,uc=float(q['dalong']),float(q['dcross'])
  t=np.deg2rad(jitter);along=ua*np.cos(t)+uc*np.sin(t);cross=uc*np.cos(t)-ua*np.sin(t)
  primary=(abs(along)<200)&(abs(cross)<1400)
  tight=(abs(along)<30)&(abs(cross)>750)&(abs(cross)<850)
  print(q['n'],'uniform relative bearing alone surviving of 4096',sum(primary),sum(tight))
  j=np.deg2rad(rng.uniform(-5,5,n));a=ua*np.cos(j)+uc*np.sin(j);b=uc*np.cos(j)-ua*np.sin(j)
  print(q['n'],'within 5 degrees',sum((abs(a)<200)&(abs(b)<1400)),sum((abs(a)<30)&(abs(b)>750)&(abs(b)<850)))
def stats():
 rows=read('native')
 for name,sel in [('all',rows),('initial',rows[:10]),('pairs',rows[4:8])]:
  z=np.sum([[int(q[k])for k in ['overview_blank','blank_filled','overview_pos','pos_lost','disk120','disk120_fail','disk120_hard_fail','disk120_missed','disk120_true']]for q in sel],0)
  print(name,z)
def check():
 z=read('outline')
 assert len(z)==13
 assert sorted([v['n']for v in z if int(v['passed'])>0 and min(float(v[k])for k in ['web18','other18','web25','other25'])>0])==['C5','C6','C7','C8']
 assert all(int(q['count'])==0 for q in read('angular') if q['clock']=='True')
 assert all(int(q['npass'])>0 for q in read('witness')if q['n']in ['C5','C6','C8']and q['tail']=='last')
 for q in read('native'):
  if q['site']in ['C5','C6','C7','C8']:
   assert int(q['open'])==int(q['open4'])==0 and float(q['corner'])>120
 print('expected primary, tail, clock and native checks reproduced')
if __name__=='__main__':run();stats();check()
