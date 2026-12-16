from descent import *
def saved():
 old={}
 for a in read('cases'):
  if a['tau']==12 and a['ratio']<=.5:old.setdefault(('zero',int(a['i'])),[]).append((a['id'],0.,0.))
 for a in read('profiles'):
  assert a['tau']==12
  x=a['request_example'];y=a['ack_example']
  assert max(abs(a['f0']+x-182),abs(a['f1']+y+2))<=6.500001
  old.setdefault(('paired',int(a['i'])),[]).append((a['id'],x,y))
 return old
def run():
 records=read('physical');grid=sc.settings()
 lookup={(str(int(q['id'])),q['w'],int(q['i'])):q for q in records}
 out=[];summary=[];old=saved()
 for (kind,i),items in old.items():
  for src,x,y in items:
   for label in ('432','433'):
    for w in ('R1','R2'):
     q=lookup[label,w,i];assert q['kin']==1
     peak=max(abs(q['f0']+x-182),abs(q['f1']+y+2))
     lim=max(peak/13,q['lim'])
     out.append(dict(src=src,mode=kind,i=i,req=x,ack=y,id=label,w=w,score=lim,full=int(lim<=1),half=int(lim<=.5),peak_hz=peak,timing=q['lim']))
 wr('locked',out)
 for which in ['zero','paired']:
  for label,w in [('432','R1'),('432','R2'),('433','R1'),('433','R2'),('both','both')]:
   r=[v for v in out if v['mode']==which and (label=='both'or (v['id']==label and v['w']==w))]
   keys=set((v['src'],v['i']) for v in r)
   tests={(src,i):max(v['score'] for v in r if v['src']==src and v['i']==i)for src,i in sorted(keys)}
   full=[k for k in tests if tests[k]<=1];half=[k for k in tests if tests[k]<=.5]
   scores={i:min(v for (src,j),v in tests.items()if j==i)for i in sorted(set(j for _,j in tests))}
   row=dict(mode=which,id=label,w=w,rows=len(keys),n=len(scores),full=len(full),unique_full=len(set(i for _,i in full)),half=len(half),unique_half=len(set(i for _,i in half)),min_worst=min(scores.values()),best_i=min(scores,key=scores.get))
   summary.append(row);print(*row.values())
 wr('locked_counts',summary)
if __name__=='__main__':run()
