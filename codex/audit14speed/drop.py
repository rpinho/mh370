from analyze import *
from trajectory_bto import integrate_trajectory,hms_to_sec,SIGMA_BFO_HZ,IGRF2014Declination
from b777_fuel import RealAtmosphere2014
atm=RealAtmosphere2014();igrf=IGRF2014Declination()
def first(r):
 h,m,s=map(float,r['t_fmt_utc'][3:-1].split(':'))
 tr=integrate_trajectory(atm,igrf,'const_true_track',r['steer_deg'],r.get('fl_cmd',r.get('fl')),'const_mach',r.get('mach_cmd',r.get('required_mach')),hms_to_sec(h,m,s),dt_sec=30)
 return (tr.bfo_res_hz[0]/SIGMA_BFO_HZ)**2
def modify(r):
 z=first(r);assert r['bfo_chi2']>z
 return dict(r,bfo_chi2=r['bfo_chi2']-z)
def process():
 rows=[]; orig=[modify(q) for q in s8['target_latitude_audit']]
 with ExitStack()as st:
  emit=tab(st,'drop','step mean_lat mode_lat mode_offset mass37_38 mass37_39 tv_baseline')
  for step in [20,10,5,2.5,1.25]:
   extra=[json.loads(q) for q in open('fits%g.jsonl'%(0 if step==20 else step))]
   assert len(extra)==(35 if step==20 else round(280/step))
   rows.extend(modify(x) for x in extra)
   f=compute_flight_likelihood_regimes(dict(s8,sweep_results=rows,target_latitude_audit=orig),lat)[0]
   q=norm(np.outer(f*soda,gaussian_bin_probs(p['off_edges'],10)[0])*(1-p['pod_eff']))
   if step==20:baseline=q
   a,b=np.unravel_index(q.argmax(),q.shape)
   emit([step,lat@q.sum(1),lat[a],p['off_centers'][b],q[48:52].sum(),q[48:56].sum(),abs(q-baseline).sum()/2])
if __name__=='__main__':process()
