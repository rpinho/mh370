import os,sys
from pathlib import Path
root=Path(os.environ['MH_ROOT'])
sys.path.insert(0,str(root/'warmturn'))
from bank import *
from overlay import assess
if __name__=='__main__':
 a=e.read(root/'hotwater/starts.csv')
 ids=sorted({int(r['i'])for r in e.read(root/'hotwater/mapped.csv')})
 assert len(ids)==133
 args=[(i,a[i],'right',d,4.) for i in ids for d in (range(80,111)if i in [0,132] else [90,100])]
 with ProcessPoolExecutor(4)as pool:out=list(pool.map(direct,args,chunksize=4))
 assert all(r['passed'] for r in out)
 assess(out,'points')
