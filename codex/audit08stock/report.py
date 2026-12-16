from bridge import *
from summarize import *
def assess(x):
 flags0=other(x)
 out={'id':x['id'],'fl':x['fl'],'mach':x['mach'],'mode':x['mode'],'time':x['rms26'],'call':x['call_51'],'later':x['bfo_later'],'fuel':x['req'],'peak7':max(abs(v)for k,v in x.items()if k.startswith('arc7_'))}
 out.update({k:int(flags0[k]) for k in ['full','clock','all4','any4','intersect']})
 return out
def check(fam):
 z=load(fam)
 for flow in ['req','req_less','req_more','req_level']:
  group=[r|{'req':r[flow]} for r in z]
  total=tally(fam+'_'+flow,group)
  if flow!='req':
   for k in ['nom','full_nom','clock','intersect']:total[k]=''
  print(fam,flow,'full / all4 / any4 / clock / all',*[total[k]for k in ('full','all4','any4','clock','intersect')])
  yield total
def compare():
 d=load('bridge');assert len(d)==455
 print('converged',sum(x['ok']for x in d))
 b=[x for x in d if other(x)['all4']]
 print('bridge four',[int(x['id'])for x in b])
 sel=[x for x in d if flags(x)['full']]
 print('full ids',[int(x['id'])for x in sel])
 for key in ['proxy_error_m','bank_max','min_thrust_kn','max_thrust_kn','max_mach','t0','t2','t5','t7','f2','f5']:
  print(key,np.round(np.percentile([x[key]for x in d],[0,50,100]),5))
 wr('sensitivity',[q for f in ['fresh','bridge']for q in check(f)])
 wr('screen',[assess(x)for fam in ['fresh','bridge']for x in load(fam)])
if __name__=='__main__':compare()
