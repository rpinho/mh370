from pathlib import Path
import csv,sys,json
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0,'<local>/agy_swarm_1213/mh370_end_of_flight_energy')
from src.score_mh370 import _mc_chunk_model_a, _percentiles,REGIMES
import numpy as np
if __name__=='__main__':
 target=json.load(open('../../markgrid/src/raw/eof_energy_bounds.json'))['mc_envelope_model_a_ncep']
 # Split by independent regime and seed. Exact original RNG order within each seed.
 jobs=[(REGIMES[i],30000+1000*i+off,150) for off in [0,197,591] for i in [0,2]]
 with ProcessPoolExecutor(4)as e:
  tables=list(e.map(_mc_chunk_model_a,jobs))
 for (reg,seed,n),rows in zip(jobs,tables):
  stats=_percentiles([r['cross_arc_nm']for r in rows])
  print(reg,seed,stats,flush=True)
  if seed%1000==0:assert stats==target[reg]['cross_arc']
  with open('samples'+str(seed)+'.csv','w')as f:
   w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
