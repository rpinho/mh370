from descent import *
def run():
 data=[];refs=[];summary=[];transfer=[];ranges=[]
 slopes=sc.settings()
 old={}
 for s in prior():
  z=batch(s);q=counts(s,z);print(q,flush=True)
  orig=next(a for a in read('stats')if a['id']==s['id']and a['tau']==12)
  for x,y in zip(['kin','timing','zero','zero_half'],['kin','timing','nominal','tight']):assert q[x]==orig[y]
  refs.append(q)
  for label,src,mask in [('zero',read('cases'),hits(z,.5)[2]),('warm',read('profiles'),hits(z,.5)[3])]:
   idx={int(v['i'])for v in src if v['id']==s['id'] and v['tau']==12 and (label=='warm'or v['ratio']<=.5)}
   assert idx==set(np.where(mask)[0])
   old.setdefault(label,set()).update(idx)
  del z
 assert [sum(r[k]for r in refs)for k in ('warm','time_half','warm_half','both')]==[912,3524,262,30]
 wr('recovered',refs)
 states=list(starts());wr('initial',states)
 for s in states:
  z=batch(s);q=counts(s,z);summary.append(q)
  print(*q.values(),flush=True);head={k:s[k]for k in ['id','w','sec']}
  for name,idx in old.items():
   d=counts(s,{k:v[sorted(idx)]for k,v in z.items()})
   transfer.append(dict(group=name,**d))
  for name,m in zip(['kin','timing','zero','warm','both'],[*hits(z),hits(z)[2]&hits(z)[3]]):
   if not any(m):continue
   r=dict(**head,subset=name)
   for a in ('b0','b1','f0','f1','h0','h1','sink0','sink1','lim','freq'):
    r['min_'+a]=min(z[a][m]);r['max_'+a]=max(z[a][m])
   ranges.append(r)
  for i in np.where(z['kin'])[0]:
   data.append(dict(**head,flat=slopes[i,0],a=slopes[i,1],b=slopes[i,2],**{k:v[i]for k,v in z.items()}))
 wr('transfer',transfer);wr('totals',summary);wr('ranges',ranges);wr('physical',data)
if __name__=='__main__':run()
