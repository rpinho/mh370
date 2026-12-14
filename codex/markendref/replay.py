import sys,time
sys.dont_write_bytecode=True
from config import root,classes
sys.path.insert(0,str(root))
from src.engines import VectorizedRK4Engine
from src.physics import NCEPAtmosphere
from scipy.stats import qmc
from typing import Tuple,List,Dict
import numpy as np

NCEP_PATH=str(root/'data/raw/ncep_r2_20140307_08.npz')
s=(root/'src/search_runner.py').read_text()
s=s[s.index('BOUNDS:'):s.index('    cls = mask.classify_points')]
for a,b in [
 ('mask = SearchAreaMask(SEARCH_DIR)',''),
 ('pool_P = P\n','pool_P = P\n    family = np.arange(n_init)\n    parent = family.copy()\n'),
 ('parents = pool_P[np.array(elite_idx)]','parents = pool_P[np.array(elite_idx)]\n        print(model_class,rnd,len(parents),flush=True)'),
 ('pool_P = np.vstack','family = np.r_[family[elite_idx],family[elite_idx][pick]]\n        parent = np.r_[np.arange(len(parents)),pick]\n        pool_P = np.vstack')]:
    assert s.count(a)==1
    s=s.replace(a,b)
s+="""
    good = (res['chi2_red']<=2) & res['fuel_ok'] & res['mekar_ok'] & res['drift_ok']
    return P_final[good],family[cand_idx][good],parent[cand_idx][good],res,good,eng
"""
exec(s)
i=int(sys.argv[1])
c=classes[i]
p,f,pa,r,m,eng=run_class_search((c,20260308+(2+i)*101))
d=np.load(root/'results/viable_endpoints.npz')
ix=d['model_class']==c
print(c,len(p),ix.sum(),len(np.unique(f)),flush=True)
for field in ('end_lat','end_lon','arc7_lat','arc7_lon','chi2_red','fuel_margin_kg'):
    a,b=r[field][m],d[field][ix]
    assert a.shape==b.shape
    print(field,np.max(abs(a-b)),flush=True)
    np.testing.assert_array_equal(a,b)
q=p.copy()
q[:,-1]=np.where(p[:,-1]>0,p[:,-1]-90,p[:,-1]+90)
rr=eng.evaluate_batch(c,q,dt_hr=0.025)
for field in ('chi2_red','arc7_lat','arc7_lon','fuel_margin_kg','mekar_ok','fuel_ok'):
    assert np.array_equal(rr[field],r[field][m])
np.savez(c,p=p,f=f,pa=pa,shift=np.c_[rr['end_lat'],rr['end_lon']],passcut=rr['drift_ok'])
