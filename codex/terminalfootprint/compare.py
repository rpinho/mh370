from overlay import *
if __name__=='__main__':
 flight=e.read('flight.csv');actual=e.read('spatial.csv');fast=e.read('fast.csv')
 rows=[]
 for r in actual:
  q=next(a for a in flight if (a['mode'],a['i'])==(r['mode'],r['i']))
  diff=c.g.inv(float(q['lon']),float(q['lat']),float(r['lon']),float(r['lat']))[2] if r['passed']==q['passed']=='1' else ''
  rows.append(dict(**r,fixed_pass=q['passed'],dist_m=diff))
 e.write('comparison',rows)
 assert all(float(r['err'])<.1 for r in actual+fast)
 print('different decisions',sum(r['passed']!=r['fixed_pass']for r in rows))
 print('max shift',max(r['dist_m']for r in rows if r['dist_m']!=''))
 assess(actual,'mapped')
 if any(r['passed']=='1'for r in fast):assess(fast,'quickmap')
