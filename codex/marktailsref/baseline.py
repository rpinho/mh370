import json
from src.score_mh370 import _mc_chunk_model_a,_mc_chunk_model_c,REGIMES
regime='rat_only_glide'
i=REGIMES.index(regime)
def run(kind):
    return (_mc_chunk_model_a((regime,30000+1000*i,150)) if kind=='a'
            else _mc_chunk_model_c((regime,20000+1000*i,2000)))
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(max_workers=2) as ex:
        a,c=ex.map(run,'ac')
    with open('reference.json','w') as f:
        json.dump({'A':a,'C':[v['cross_arc_nm'] for v in c]},f)
