import os,sys
from pathlib import Path
base=Path(os.environ['MH_ROOT']).resolve()
sys.path.insert(0,str(base/'lightjoin'))
import both
from both import e,np,ProcessPoolExecutor
def run(t):
 z,bend,r=t
 def decode_epoch(x):return (*list(both.ref+x[:5]*both.scale),float(bend))
 both.decode=decode_epoch
 ans=both.run((z,0,r))
 ans.pop('extra')
 return dict(bend=bend,**ans)
if __name__=='__main__':
 both.controls()
 arrivals={(r['site'],r['cal']):{k:float(r[k])for k in ['x','y','kt','hdg','h']}for r in e.read(base/'longwidth/states.csv')}
 rows=[r for r in e.read(base/'uniformfit/results.csv')if r['mode']=='joint']
 with ProcessPoolExecutor(6)as pool:
  out=[]
  for q in pool.map(run,[(arrivals[r['site'],r['cal']],b,r)for b in range(4500,9901,900)for r in rows]):
   out.append(q)
   if len(out)%51==0:
    group=out[-51:]
    print(q['bend'],sum(r['joined']for r in group),sum(r['pass_t']for r in group),sum(r['tmax']<=58 for r in group),sum(r['pass_f']for r in group),min(r['tmax']for r in group),max(r['tmax']for r in group),flush=True)
 e.write('epochs',out)
