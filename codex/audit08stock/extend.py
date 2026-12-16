from scores import *
from counts import flags
grid=sorted(rows,key=lambda r:(r['fl_cmd'],r['mach_cmd']))
def extra(q,raw):
 ts=np.array([t.hms_to_sec(18,25,27.421),t.hms_to_sec(18,27,3.905),t.hms_to_sec(18,27,4.405),t.hms_to_sec(18,27,8.404),*early])
 ts0=np.unique(np.r_[np.arange(start,early[-1],1.),ts])
 p=flight(ts0,q['fl'],q['mach'],q['steer'],q['turn'],'center')
 residuals=timing(p,ts)-[12520,12560,12520,12520,12500,12480]
 dur=np.array([63,29,29,29,29,29])
 q.update({'early%d'%i:e for i,e in enumerate(residuals)})
 q.update(common_lower=max(-residuals-dur),common_upper=min(-residuals+dur),largest_width=max(abs(residuals/dur)),earlier_pass=int(raw in passed))
 return q
if __name__=='__main__':
 data=[]
 for j,r in enumerate(grid):
  tr,turn,n,success=fit(r,'center',4,True)
  q=diagnostics(j,'center','fresh',tr,turn,dt=2.,records=grid)
  q.update(n=n,ok=int(success))
  data.append(extra(q,r))
  if j%65==64:print(j+1,flush=True)
 wr('fresh',data)
