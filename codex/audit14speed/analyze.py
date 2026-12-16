from transfer import *
import json,csv
from contextlib import ExitStack
from pathlib import Path
p=dict(np.load('master_posteriors_2d.npz'));d=dict(np.load('results.npz'))
s6=json.load(open('study6.json'));s8=json.load(open('study8.json'))
lat=p['lat_centers'];soda,_=load_drift_sst_likelihood(s6,lat)
def norm(x):return x/x.sum()
t=s6['sensitivity_grid']['advected_soda']['lag14d_sig1.0C']['joint']['A_soda_synoptic']
log=np.array(t['log_likelihood']);alt=norm(np.exp(np.interp(lat,s6['metadata']['arc_lats'][::-1],log[::-1])-max(log)))
np.testing.assert_allclose(norm(np.exp(log-log.max())),t['posterior'],atol=5.2e-7)
def source():
 seen={}
 for r in s8['sweep_results']:
  if r['mode']=='const_true_track'and r['speed_mode']=='const_mach':
   key=r['fl_cmd'],r['mach_cmd']
   if key in seen:assert r==seen[key]
   seen[key]=r
 return list(seen.values())
def interval(rows,r):
 a=sorted([z for z in rows if r['fl_cmd']==z['fl_cmd']],key=lambda z:z['lat_arc7'])
 assert a[0]['lat_arc7']<r['lat_arc7']<a[-1]['lat_arc7']
 x=[z['lat_arc7']for z in a]
 def pred(key):return np.interp(r['lat_arc7'],x,[z[key]for z in a])
 calc=lambda f:f('bto_chi2')+f('bfo_chi2')+(f('fuel_margin_kg')/1000)**2
 err=calc(pred)-calc(r.get)
 return [r[k]for k in ['fl_cmd','mach_cmd','lat_arc7','t_fmt_utc','bto_chi2','bfo_chi2','fuel_margin_kg']]+[pred('bto_chi2'),pred('bfo_chi2'),pred('fuel_margin_kg'),err,err/(2*np.log(10))]
def tab(st,name,fields):
 f=csv.writer(st.enter_context(open(name+'.csv','w')));f.writerow(fields.split());return f.writerow
def run(steps):
 rows=source();assert len(rows)==35
 with ExitStack()as st:
  trial=tab(st,'holdout','step fl mach lat turn bto bfo fuel predicted_bto predicted_bfo predicted_fuel delta_score log10_direct_to_interpolated')
  summary=tab(st,'effect','step model drift mask prior_mean posterior_mean mode_lat mode_offset share37_38 share37_39 share34_36 miss40 tv_baseline tv_prior_resolution top10_shared')
  values=tab(st,'latitude','step model latitude flight drift combined post_source post_native')
  prev={}
  for step in steps:
   if step!=20:
    extra=[json.loads(s)for s in open('fits%g.jsonl'%step)]
    assert len(extra)==round(7*40/step)
    for r in extra:trial([step,*interval(rows,r)])
    rows.extend(extra)
   f1,f2,diag=compute_flight_likelihood_regimes(dict(s8,sweep_results=rows),lat)
   print(step,diag['r1_peak_lat_deg'],diag['r1_mean_lat_deg'])
   for i,flight in enumerate([f1,f2,f2],1):
    off,_=gaussian_bin_probs(p['off_edges'],45 if i==3 else 10)
    ll=norm(flight*soda)
    P=np.outer(ll,off)
    if step==20:np.testing.assert_allclose(P,p['r%d_prior'%i],rtol=1e-12,atol=1e-14)
    full=[norm(P*(1-d['pod_'+k])).sum(1)for k in ['source','native']]
    for line in zip(lat,flight,soda,ll,*full):values([step,i,*line])
    for kind,drift in [('rounded',soda),('log',alt)]:
     prior=np.outer(norm(flight*drift),off)
     for mask in ('source','native'):
      M=prior*(1-d['pod_'+mask]);q=norm(M)
      orig=norm(p['r%d_prior'%i]*(1-d['pod_'+mask]))
      def top(z):return set(np.argsort(-z.ravel())[:10])
      key=(i,kind,mask)
      u,v=np.unravel_index(q.argmax(),q.shape)
      z=[lat@prior.sum(1),lat@q.sum(1),lat[u],p['off_centers'][v],q[48:52].sum(),q[48:56].sum(),q[36:44].sum(),M.sum(),abs(q-orig).sum()/2,abs(q-prev.get(key,q)).sum()/2,len(top(q)&top(orig))]
      prev[key]=q
      if mask=='source' and kind=='rounded':print(i,np.round(z,5))
      summary([step,i,kind,mask,*z])
if __name__=='__main__':run([20,10,5,2.5,1.25])
