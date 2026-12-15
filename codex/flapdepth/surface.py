from evaluate import *
out=[]
for tag,h in [('surface',0.),('wind012',.012),('wind030',.03)]:
 for cohort in ['lost','unknown']:
  dif=[]
  for r in rows('cohort'):
   if r['state']!=cohort:continue
   k=r['id']
   z,=[q for q in rows('historical')if q['id']==k and q['t1']=='360'and float(q['windage'])==h]
   p,=[q for q in rows('predictions')if q['model']=='2023' and q['id']==k and q['scenario']==tag and q['hours']=='360']
   assert abs(float(z['stationary_km'])-float(p['zero_km']))<.00001
   b=float(p['error_km']);a=float(z['halfstep_error_km'])
   assert np.isfinite(a+b)
   dif.append([a,b,a-b])
   out.append(dict(id=k,cohort=cohort,tag=tag,hycom=a,bran=b,still=z['stationary_km']))
  assert len(dif)==(6 if cohort=='lost'else 3)
  print(tag,cohort,'HYCOM, BRAN, paired difference',np.median(dif,axis=0),'BRAN wins',np.sum(np.array(dif)[:,2]>0))
save('surface',out)
