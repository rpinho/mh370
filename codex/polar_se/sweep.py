from extend import *
if __name__=='__main__':
 checks()
 original=json.load(open('extended.json'))[1]
 assert original['case']=='0.15free'
 rows=[dict(original,case=str(f),mix=f)for f in [0.,original['mix']-.01,original['mix']+.01,1.]]
 newchecks(rows)
 with ProcessPoolExecutor(3)as pool:
  results=list(pool.map(verify_one,[(r,'R1',e)for r in rows for e in ['air','ground']]))
 write('sweep.csv',results)
