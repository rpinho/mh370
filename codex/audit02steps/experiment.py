import acoustic_stresstest as a
import numpy as np,inspect,sys,json,csv,os,math
from multiprocessing import Pool
from functools import lru_cache
points=json.load(open('acoustic_stresstest.json'))['test1_source_depth_and_clipping_audit']
@lru_cache(None)
def ocean():
 return a.CompositeOceanEnv('gmrt_sio_ha01_ha08s_med.nc','gmrt_314s_326s_high.nc','woa18_march_io.npz')
def solve(q):
 i,station,cap,n,dr=q;p=points[i];s=a.STATIONS[station];old=p['stations'][station]
 lat,lon=a.seventh_arc_point(p['arc_lat'],p['offset_nm'])
 t=ocean().extract_transect(lat,lon,s['lat'],s['lon'],dr_km=dr,z_grid=np.linspace(0.,8000.,n+1))
 ref=t['depth_m']
 # Use published physical source depth (before rounding) for both test cases, even under changed depth grids.
 if n!=256 or dr!=2:ref0=ocean().extract_transect(lat,lon,s['lat'],s['lon'],dr_km=2.,z_grid=np.linspace(0.,8000.,257))
 else:ref0=t
 z=float(np.clip(ref0['z_sofar_r'][0],10.,max(20.,float(ref0['depth_m'][0])-200.)))
 if cap==0:proc=a.run_pe_tl
 else:
  text=inspect.getsource(a.run_pe_tl)
  assert text.count('if h_mid < 3200.0:')==1
  text=text.replace('if h_mid < 3200.0:', 'if (real_depth[ir]+real_depth[ir+1])/2 < 3200.0:')
  if cap>0:text=text.replace('n_sub = max(1, int(np.ceil(dr_tot / max_dr_sub)))','n_sub = max(1, int(np.ceil(dr_tot / min(max_dr_sub, cap))))')
  gl=dict(vars(a),real_depth=ref,cap=cap)
  exec('from __future__ import annotations\n'+text,gl);proc=gl['run_pe_tl']
 rows=[]
 for label,zs in [('sofar_clamp200m',z),('surface_10m',10.)]:
  assert abs(zs-old[label]['z_s_eff'])<=.051
  real,flat=[proc(t['r_km'],h,t['z_grid'],t['c_zr'],freq_hz=5.,z_s=zs,z_r=s['z_r'],alpha_bot_dB_per_lambda=.5,c_bot_shallow=2800.)for h in (ref,np.full_like(ref,5000.))]
  if cap==0 and n==256 and dr==2:
   for b,key in [(real,'tl_real_dB'),(flat,'tl_flat_dB'),(real-flat,'delta_tl_dB')]:
    assert round(b,2)==old[label][key],(q,label,b,key,old[label][key])
  rows.append(dict(point=p['id'],station=station,source=label,depth=zs,cap=cap,n=n,dr=dr,real=real,flat=flat,loss=real-flat,reported=old[label]['delta_tl_dB']))
 return rows
def run(filename,conditions,subset=None):
 jobs=[(i,s,*cond) for cond in conditions for i in range(9) for s in a.STATIONS if subset==None or (i,s) in subset]
 with Pool(int(os.getenv('NPROC','3')))as pool,open(filename+'.csv','w')as f:
  for i,r in enumerate(pool.imap(solve,jobs,chunksize=1)):
   if i==0:w=csv.DictWriter(f,list(r[0]));w.writeheader()
   w.writerows(r);f.flush()
   if i%9==8:print(i+1,jobs[i],flush=True)
if __name__=='__main__':
 if sys.argv[1]=='base':run('original',[(0,256,2.)])
 elif sys.argv[1]=='cap':run('cap',[(k,256,2.)for k in (-1,1000,500,250,125)])
