from experiment import *
def split_solver(q):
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
  if cap<0:
   assert cap in (-2,-3)
   text=text.replace("250.0 if freq_hz <= 8.0 else 125.0",str(125. if cap==-2 else 250.))
   text=text.replace("2000.0 if freq_hz <= 8.0 else 1000.0",str(250. if cap==-2 else 125.))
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
