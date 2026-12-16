import numpy as np,csv
from contextlib import ExitStack
def load(k):
 with np.load(k+'.npz')as f:return dict(f)
d,p,r,g=map(load,['results','master_posteriors_2d','repeat','grid_2d_coverage_pod'])
def same(a,b):np.testing.assert_allclose(a,b,atol=1e-9,rtol=1e-11)
def order(a):
 ids=np.argsort(-a.ravel(),kind='stable');rank=np.empty_like(ids);rank[ids]=np.arange(1,len(ids)+1)
 return rank.reshape(a.shape)
miss=['miss_in','miss_out'];excess=['excess_vector','excess_alpha','excess_both']
A=d['area']
for v,w in [('area','area_km2'),('pod_source','pod_eff'),('atsb_source','atsb_frac'),('oi','oi_frac'),('union_source','any_sonar_frac'),('slope','mean_slope_deg')]:same(d[v],g[w])
for v,w in [('atsb',''),('union','_beyond_oi'),('pod','_detect')]:
 same(d[v+'_native']-d[v+'_source'],sum(d[x+w]for x in miss)-sum(d[x+w]for x in excess))
same(d['pod_native'],(d['pod_even']*25+d['pod_odd']*24)/49)
with ExitStack()as st:
 def writer(file,header):
  w=csv.writer(st.enter_context(open(file+'.csv','w')));w.writerow(header.split());return w.writerow
 summary=writer('scenarios','model case miss40 miss20_given_miss40 top10_shared total_variation first_lat first_offset first_share core34_36 core37_38')
 differences=writer('differences','model row col lat offset source_earlier native_earlier oi source_union native_union source_miss_mass native_miss_mass source_share native_share source_rank native_rank')
 geo=writer('area','region '+ ' '.join(['area']+[x for x in d if not x.startswith(('dep','pod','slope','extent','area'))]))
 extra=writer('increment','model coverage scenario projected_area new_area gain new_gain earlier_only_gain oi_only_gain both_gain revisit_share nested_gain')
 lat=-p['lat_centers'][:,None]
 for l,h in [(25,40),(25,39.5),(34,36),(37,38)]+[(k,k+1)for k in range(32,40)]:
  weights=A*(lat>=l)*(lat<h)
  geo([f'{l}-{h}',weights.sum(),*[(weights*d[x]).sum() for x in d if not x.startswith(('dep','pod','slope','extent','area'))]])
 for i in (1,2,3):
  P=p[f'r{i}_prior'];base=P*(1-d['pod_source']);Q=base/base.sum();same(Q,p[f'r{i}_post'])
  for tag in [k for k in d if k.startswith('pod') or k in ['dep_source','dep_native']]:
   m=P*(1-d[tag]);q=m/m.sum();idx=np.unravel_index(q.argmax(),A.shape)
   vals=[m.sum(),q[:,4:12].sum(),((order(q)<=10)&(order(Q)<=10)).sum(),np.abs(q-Q).sum()/2,-lat[idx[0],0],p['off_centers'][idx[1]],q[idx],q[36:44].sum(),q[48:52].sum()]
   summary([i,tag,*vals])
   if tag in ('pod_source','pod_native','dep_native'):print(i,tag,np.round(vals,6))
   if tag=='pod_native':
    s=order(Q);u=order(q)
    for j in np.argsort(-np.abs(m-base).ravel()):
     x,y=divmod(j,16)
     differences([i,x,y,-lat[x,0],p['off_centers'][y],*[c[x,y] for c in [d['atsb_source'],d['atsb_native'],d['oi'],d['union_source'],d['union_native'],base,m,Q,q,s,u]]])
  for case in sorted({k.split('__')[0]for k in r}):
   for source in ['original','native']:
    def term(name):return r[case+'__'+source+'_'+name]
    gain,new,tow,oi,both,nest=[np.sum(P*term(k)/A)for k in ['direct','new_gain','tow_gain','oi_gain','both_gain','nested_gain']]
    same(gain,new+tow+oi+both)
    assert new<=nest+1e-11 and nest<=gain+1e-11
    vals=[r[case+'__area'].sum(),term('new_area').sum(),gain,new,tow,oi,both,1-new/gain if gain>1e-12 else '',nest]
    extra([i,source,case,*vals])
    if i>1 and case=='all_1234_r5p5':print(i,source,np.round(vals,7))
