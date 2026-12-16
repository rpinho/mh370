import numpy as np,csv
def records(name):
 with open(name+'.csv')as f:return list(csv.DictReader(f))
d,p,g,r,c=[dict(np.load(q+'.npz'))for q in ['results','master_posteriors_2d','grid_pods_cache','repeat','cell']]
def same(x,y,tol=1e-10):np.testing.assert_allclose(x,y,atol=tol,rtol=1e-12)
z=(36,10)
w=np.cos(np.radians(c['lat']))
same(np.average(c['source'],weights=w),d['atsb_source'][z])
same(np.average(c['native']/49,weights=w),d['atsb_native'][z])
assert c['source'].size==8783
for row in records('detail'):
 assert float(row['pixels'])>14000000
 assert abs(float(row['any'])-d['atsb_native'][z])<.0005
 assert abs(float(row['outside_and_gp'])-d['miss_out'][z])<.003
 assert abs(float(row['blank_km2'])-2.89)<.01
same(g['area_km2'],d['area'])
no={'source':'original','native':'native'}
for case in sorted({k.split('__')[0]for k in r}):
 same(r[case+'__area'],g['armada_km2_'+case])
 same(r[case+'__original_new_area'],g['armada_new_km2_'+case])
 same(r[case+'__original_direct']/d['area'],g['pod_eff_'+case]-g['pod_eff_2018'])
for k in ['native','source','outside','inside','center','even','odd']:
 x=p['r2_prior']*(1-d['pod_'+k])
 rank=1+int((x>x[z]).sum());assert rank==(2 if k in ['source','inside']else 36)
 print(k,'rank',rank,'fraction',d['atsb_'+k][z])
for name,value in no.items():
 for case in ['none','official_23_r5p5','all_1234_r5p5']:
  delta=0 if case=='none'else r[case+'__'+value+'_direct']/d['area']
  x=p['r2_prior']*(1-d['pod_'+name]-delta)
  rank=1+int((x>x[z]).sum())
  assert rank==(2 if name=='source' else (34 if case.startswith('all')else 36))
  print(name,case,rank,x[z]/x.sum(),np.unravel_index(np.argmax(x),x.shape))
change=d['atsb_native']-d['atsb_source']
print('changed by more than 10pp',np.sum(abs(change)>.10),'increases',np.sum(change>.10))
print('native-only in/out, excess',*((d[k]*d['area']).sum() for k in ['miss_in','miss_out','excess_vector','excess_alpha','excess_both']))
print('delayed narrow original top 10 replaced')
for row in records('differences'):
 if row['model']=='2' and ((int(row['native_rank'])<=10)!=(int(row['source_rank'])<=10)):
  print(row['lat'],row['offset'],row['source_rank'],row['native_rank'])
