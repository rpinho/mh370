import path
from evaluate import *
base=traces.copy()
def addcase(tag,duration):
 label=tag+'_'+str(duration)
 traces[label]=base[tag]|{'hold_dur_min':duration}
 return label
def run():
 path.change=t.hms_to_sec(19,27,0)
 import evaluate
 evaluate.change=path.change
 result=[]
 for tag in base:
  for duration in np.arange(22.,44.01,.5):
   label=addcase(tag,duration)
   for fl in (350.,370.,380.,390.,400.):
    m,s=fit(label,.96,'early',2.,fl)
    q=assess(label,.96,'early',1.,fl,m,s)
    result.append(dict(id=len(result),family=tag,hold=duration,**q))
   prefix.cache_clear()
   if len(result)%75==0:print('done',len(result),flush=True)
 wr('durations',result)
if __name__=='__main__':run()
