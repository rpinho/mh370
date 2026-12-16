from analyze import *
def ablate():
 rows=source()
 with ExitStack() as st:
  out=tab(st,'within','step subdivisions mask latitude_mean mode_lat mode_offset mode_share mass37_38 mass37_39 tv_centre tv_previous')
  keep=tab(st,'strict','step total passed north south')
  old={}
  for step in [20,10,5,2.5,1.25]:
   if step!=20:rows.extend(json.loads(s)for s in open('fits%g.jsonl'%step))
   strict=[q for q in rows if q['bto_rms_us']<=60 and q['bfo_rms_hz']<=12 and abs(q['fuel_margin_kg'])<=1000]
   keep([step,len(rows),len(strict),max(q['lat_arc7']for q in strict),min(q['lat_arc7']for q in strict)])
   centre={}
   for n in [1,16,64,256]:
    x=(lat[:,None]+(.5-(np.arange(n)+.5)/n)*.25).ravel()
    f=compute_flight_likelihood_regimes(dict(s8,sweep_results=rows),x)[0]
    v=load_drift_sst_likelihood(s6,x)[0]
    prior=np.outer(norm((f*v).reshape(60,n).sum(axis=1)),gaussian_bin_probs(p['off_edges'],10)[0])
    for mask in ['source','native']:
     q=norm(prior*(1-d['pod_'+mask]))
     if n==1:centre[mask]=q
     a,b=np.unravel_index(q.argmax(),q.shape)
     k=(mask,n)
     out([step,n,mask,lat@q.sum(1),lat[a],p['off_centers'][b],q.max(),q[48:52].sum(),q[48:56].sum(),abs(q-centre[mask]).sum()/2,abs(q-old.get(k,q)).sum()/2])
     old[k]=q
def check():
 for n in [1,2]:
  zero=p[f'r{n}_prior']
  delta=norm(zero*(alt/soda)[:,None])
  print(n,'drift-only TV',abs(zero-delta).sum()/2)
 assert len(list(open('fits1.25.jsonl')))==224;ablate()
if __name__=='__main__':check()
