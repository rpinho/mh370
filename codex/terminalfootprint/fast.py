from spatial import *
if __name__=='__main__':
 rows=e.read('starts.csv');args=[(j,r,'fast'+str(n))for j,r in enumerate(rows)if r['sec']=='360'for n in (12,15,18,21,24)]
 with ProcessPoolExecutor(4)as pool:a=list(pool.map(direct,args,chunksize=4))
 assert len(a)==100
 e.write('fast',a)
 print('quick recovery passes',sum(r['passed']for r in a),'load fail',sum(r['n_max']>2 for r in a),'CAS fail',sum(r['CAS']>330 for r in a))
