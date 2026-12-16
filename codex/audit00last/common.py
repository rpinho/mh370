from unchanged import *
def feasible(rows,warm):
 # Minimal uniform Hz tolerance for a single request offset and a single acknowledgement offset across all given states.
 x=[182-r['f0']for r in rows];y=[-2-r['f1']for r in rows]
 if not warm:return max(map(abs,x+y))
 return max(0,(max(x)-min(x))/2,(max(y)-min(y))/2,(max(x)-min(y)-6)/2,(max(y)-min(x))/2,max(x)-136,max(y)-130,17-min(x),17-min(y))
def run():
 items=saved()
 ii=sorted(set(i for _,i in items))
 states=prior()+list(starts())
 results=[];details=[]
 for s in states:
  z=batch(s,ii,.25)
  assert z['kin'].all()
  data={i:{k:v[j]for k,v in z.items()}for j,i in enumerate(ii)}
  results.append(data)
  for i in ii:details.append(dict(id=s['id'],w=s['w'],**data[i]))
 wr('refined',details)
 checks=[]
 for (mode,i),sources in items.items():
  for src,req,ack in sources:
   k=next(j for j,s in enumerate(states[:2])if s['id']==src)
   a=results[k][i]
   for j in range(2,len(states)):
    s=states[j];b=results[j][i]
    f=feasible([a,b],mode=='paired')
    g=max(abs(b['f0']+req-182),abs(b['f1']+ack+2))
    old=max(abs(a['f0']+req-182),abs(a['f1']+ack+2))
    checks.append(dict(src=src,i=i,mode=mode,id=s['id'],w=s['w'],old_f=old,new_f=g,old_lim=a['lim'],new_lim=b['lim'],delta_f0=b['f0']-a['f0'],delta_f1=b['f1']-a['f1'],min_shared_hz=f,shared_score=max(a['lim'],b['lim'],f/13),old_locked=max(a['lim'],old/13),new_locked=max(b['lim'],g/13)))
 wr('combined',checks)
 for group in ['zero','paired']:
  subset=[v for v in checks if v['mode']==group]
  for s in states[2:]:
   arr=[v for v in subset if v['id']==s['id'] and v['w']==s['w']]
   print(group,s['id'],s['w'],len(arr),sum(q['old_locked']<=.5 for q in arr),sum(q['new_locked']<=1 for q in arr),sum(q['new_locked']<=.5 for q in arr),sum(q['shared_score']<=.5 for q in arr),min(q['min_shared_hz']for q in arr),np.percentile([v['delta_f1']for v in arr],[0,50,100]))
if __name__=='__main__':run()
