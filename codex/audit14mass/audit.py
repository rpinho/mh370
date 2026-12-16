import numpy as np, csv
from contextlib import ExitStack
def load(name):
 with np.load(name+'.npz') as d:return dict(d)
g,p,h,v=map(load,['grid_2d_coverage_pod','master_posteriors_2d','grid_pods_cache','post2026_posteriors_2d'])
def same(a,b):
 np.testing.assert_allclose(a,b,rtol=0,atol=1.e-11)
D=h['pod_eff_2018'];F=h['any_2018_frac']; A=h['area_km2']
for q in (g['pod_eff'],p['pod_eff'],v['pod_eff_2018']):same(D,q)
same(F,g['any_sonar_frac']);same(A,g['area_km2'])
assert np.all(A>0)and (D<=F+1e-12).all()
for name in ['lat_centers','off_centers','lat_edges','off_edges']:
 same(g[name],p[name]);same(g[name],v[name])
core=abs(p['off_centers'])<=20
assert core.sum()==8 and D.shape==(60,16)
def stats(q):
 i,j=np.unravel_index(np.argmax(q),q.shape)
 return [g['lat_centers'][i],g['off_centers'][j],q[i,j]/q.sum(),(q/(A/A.mean())).argmax()]
def run():
 with ExitStack() as stack:
  def table(name,fields):
   w=csv.writer(stack.enter_context(open(name+'.csv','w')));w.writerow(fields.split());return w.writerow
  mass=table('mass','regime prior20 miss40 miss20 conditional20 outside_mask inside_mask outside_share conditional20_outside_mask')
  update=table('update','regime scenario gain max_new min_new min_revisit_share max_revisit_share weighted_added_footprint weighted_revisited_footprint')
  rank=table('rank','regime case residual total_variation top10_common top_lat top_offset top_share density_top_index')
  for i,reg in enumerate(['regime_1_zero_loiter','regime_2_late_fmt_delay','regime_3_glide_ber_edge'],1):
   P=p['r%d_prior'%i]; M=P*(1-D); Q=M/M.sum();un=P*(1-F);im=P*(F-D)
   same(P.sum(),1);same(Q,p['r%d_post'%i]);same(un+im,M)
   r=[i,P[:,core].sum(),M.sum(),M[:,core].sum(),Q[:,core].sum(),un.sum(),im.sum(),un.sum()/M.sum(),un[:,core].sum()/M.sum()]
   mass(r);print('mass',np.round(r,6))
   def top(q):return set(np.argsort(-q.ravel())[:10])
   for n,t in [('prior',P),('model',M),('flat_matched',P*(1-F*(P*D).sum()/(P*F).sum())),('flat90',P*(1-.90*F)),('flat99',P*(1-.99*F)),('mask_only',un)]:
    z=[i,n,t.sum(),abs(t/t.sum()-Q).sum()/2,len(top(Q)&top(t)),*stats(t)]
    rank(z);print('rank',i,n,np.round(z[2:],5))
   def inputs(s):return h['pod_eff_'+s]-D,h['armada_new_km2_'+s]/A,h['armada_frac_'+s]
   o='official_23_r5p5';c='contract_234_r5p5';u='all_1234_r5p5'
   for s,base in [(o,None),(c,None),(u,None),('all_1234_r3p0',None),('all_1234_r8p0',None),(u,c),(c,o)]:
    t,b,a=inputs(s)
    if base:
     t0,b0,a0=inputs(base)
     t,b,a=t-t0,b-b0,a-a0
    elif s in [o,c,u]:
     post=P*(1-h['pod_eff_'+s]);same(post/post.sum(),v[reg+'_'+s+'_post'])
     delta=h['pod_eff_'+s+'_ais_disc']-D;same(delta,t*(492./639.7))
     if s==u:
      disc=P*(1-h['pod_eff_'+s+'_ais_disc']);same(disc/disc.sum(),v[reg+'_'+s+'_ais_disc_post'])
    rep=a-b
    for x in [t,b,rep,1-F-b,F-rep,.92*a-t]:assert x.min()>-1.e-10,x.min()
    # Upper bound on new contribution, and complement of upper bound on revisit contribution.
    high=np.minimum(t,.92*b)
    low=np.maximum(0,t-.92*np.minimum(rep,F-D))
    assert (high-low).min()>-1.e-10
    gain,hi,lo,new,overlap=[(P*x).sum()for x in [t,high,low,b,rep]]
    z=[i,s+('_less_'+base if base else ''),gain,hi,lo,*([1-hi/gain,1-lo/gain]if gain>1e-12 else ['','']),new,overlap]
    update(z)
    if i>1:print(z[1],np.round(z[2:],7))
if __name__=='__main__':run()
