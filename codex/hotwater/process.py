import os,sys,csv,numpy as np
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
base=Path(os.environ['MH_ROOT']).resolve()
sys.path.insert(0,str(base/'poweredjoin'))
from integrate import audit
import join as j
def entries(p):return list(csv.DictReader(open(p)))
L={d['id']:{k:(float(x) if k!='id' else x) for k,x in d.items()} for d in entries(base/'poweredjoin/loss.csv')}
def one(row):
 assert np.array_equal([float(row[k]) for k in ['flat','a','b']],j.sc.settings()[int(row['i'])])
 r=audit(row,L[row['id']])
 u,v=182-r['f0'],-2-r['f1']
 lo=max(17,u-12.5,v-6.5);hi=min(130,u+6.5,v+6.5)
 ack=(lo+hi)/2
 req=np.clip(u,ack,ack+6)
 good=r['M']<=.87 and r['CAS']<=330 and r['minload']>=0 and r['maxload']<=2 and r['CL']<=1.2
 fits=int(good and max(r['alt'],r['dst'])<=.5 and hi>=lo)
 if fits:assert abs(req-u)<=6.500001 and abs(ack-v)<=6.500001
 for k in ['tight','passed','freq']:r['cold_'+k]=r.pop(k)
 return dict(**r,flight=int(good),timing=int(max(r['alt'],r['dst'])<=.5),ack_min=lo,ack_max=hi,hot=fits,delta0=r['f0']-float(row['f0']),delta1=r['f1']-float(row['f1']))
if __name__=='__main__':
 rows=entries('profiles.csv')
 assert len(rows)==len({(r['id'],r['i']) for r in rows})==262
 with ProcessPoolExecutor(5)as pool:a=list(pool.map(one,rows,chunksize=5))
 j.e.write('checked',a)
 print('flight timing accepted',*[sum(x[k] for x in a) for k in ['flight','timing','hot']])
 for k in ['delta0','delta1','err_m','h1','sink1','ack_min','ack_max']:
  print(k,min(x[k] for x in a),max(x[k] for x in a))
