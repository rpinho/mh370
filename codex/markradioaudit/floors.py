from earliest import *
from functools import lru_cache
def runall():
    out=[]
    for r in read('bounds'):
        if int(r['tail_m'])!=2000:continue
        id=int(r['id']);ep=r['ep']
        clock=float(r['lower_s'])-1e-4
        count=0;earliest=np.inf
        for k in range(1,11):
            for m in methods:
                n,d=assess(ep,id,k,m,clock)
                count+=n;earliest=min(earliest,d)
        out.append([id,ep,clock,count,earliest])
        print(out[-1],flush=True)
    assert len(out)==30 and all(row[-2]==0 for row in out)
    save('floors','id ep offset_tested unresolved_subcells nearest',out)
if __name__=='__main__':runall()
