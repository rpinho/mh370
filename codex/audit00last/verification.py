from adaptive import *
def verify():
 result=[]
 old=read('combined');records=read('physical');ex=read('timed_paths')
 for name,data in [('initial',records),('exhaust',ex)]:
  for s in read(name):
   rows=[v for v in data if v['id']==s['id'] and v['w']==s['w']]
   ids={r['i']for r in rows if r['freq']<=.5 and r['lim']<=.5}
   if name=='initial':
    ids.update(v['i']for v in old if v['id']==s['id'] and v['w']==s['w']and v['new_locked']<=1)
   else:ids.update(r['i']for r in rows if r['lim']<=.5 and r['half'])
   ids.update(v['i'] for v in rows if v['CL']>=1.18 or v['M']>=.868 or v['CAS']>=327 or v['minload']<=.002 or v['maxload']>1.98)
   ids.add(min(rows,key=lambda r:max(r['lim'],r['freq']))['i'])
   for i in sorted(ids):
    v=next(v for v in rows if v['i']==i);u=independent(s,int(i))
    b0,b1,f0,f1=[np.array([u[k]])for k in ('b0','b1','f0','f1')]
    dst,alt,freq,*_=sc.scores(b0,b1,f0,f1)
    tight=int(max(dst[0],alt[0],freq[0])<=.5 and u['kin'])
    warm=int(max(dst[0],alt[0])<=.5 and sc.fits(182-f0,-2-f1,-6.5,6.5)[0][0]and u['kin'])
    result.append(dict(**u,lim=max(dst[0],alt[0]),freq=freq[0],tight=tight,warm=warm,delta_hz=max(abs(u[k]-v[k])for k in ('f0','f1')),delta_us=max(abs(u[k]-v[k])for k in ('b0','b1'))))
   print(name,s['id'],s['w'],len(ids),flush=True)
 wr('adaptive',result)
 print(len(result),*[max(v[k] for v in result)for k in ('energy_m','delta_us','delta_hz')])
 assert [(q['id'],q['w'],q['i']) for q in result if not q['kin'] and q['sec']==120 and q['freq']<=.5 and q['lim']<=.5].count((433.,'R2',201))==1
 assert all(v['energy_m']<.01 and v['delta_us']<.1 and v['delta_hz']<.5 for v in result)
if __name__=='__main__':verify()
