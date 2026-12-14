from audit import *
if __name__=='__main__':
 cases=e.read('cases.csv')
 z=[a for a in cases if max(float(a[k])for k in ['dst','alt','freq'])<=.5]
 with ProcessPoolExecutor(4)as pool:rows=list(pool.map(audit,z,chunksize=3))
 for r in rows:r['narrow']=int(r['passed'] and max(r[k]for k in ['dst','alt','freq'])<=.5)
 e.write('narrow',rows)
 for sec in ('120','240','360'):
  take=[r for r in rows if r['sec']==sec and r['narrow']]
  print(sec,len(take),'of',sum(r['sec']==sec for r in rows))
  for k in ['h0','h1','kt0','sink0','sink1','M','CAS','CL']:
   print(k,min(r[k]for r in take),max(r[k]for r in take))
 print('energy',max(r['err_m']for r in rows))
 assert max(r['err_m']for r in rows)<.1
