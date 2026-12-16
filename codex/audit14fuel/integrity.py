from verify import read
from rank import *
from math import isclose
def main():
 assert len(read('runs'))==500
 assert max(abs(r['hub']-r['source'])for r in runs[:455])<.06
 assert max(abs(r['hub']-r['source'])for r in runs[455:])<6
 assert len(read('summary'))==630
 assert len(read('holds'))==72
 assert len(read('delay'))==30
 assert len(read('detail'))==5400
 for name in ['bounds','south','reach']:assert len(read(name))==12
 strict=[r for r in read('holds') if r['step']=='5.0'and r['strict']=='True' and r['scale']=='1.0' and r['stock']=='boeing']
 assert len(strict)==3
 assert all(2130<float(r['early_s'])<2150 for r in strict)
 assert all(abs(float(x['margin'])-float(x['published_margin']))<6 for x in read('holds')if x['step']=='5.0'and x['stock']=='hub')
 # Rebuild the leading cells with bracketed interpolation and the archived along-offset probabilities.
 for step in [20,1.25]:
  for stock in ['hub','boeing']:
   rows=dataset(stock,step)['sweep_results']
   result=[]
   for i,L in enumerate(lat):
    if not -39.30<=L<=-36.45:continue
    score=0
    for h in sorted(set(x['fl_cmd']for x in rows)):
     z=[x for x in rows if x['fl_cmd']==h]
     l=max((x for x in z if x['lat_arc7']<=L),key=lambda r:r['lat_arc7'])
     u=min((x for x in z if x['lat_arc7']>L),key=lambda r:r['lat_arc7'])
     w=(L-l['lat_arc7'])/(u['lat_arc7']-l['lat_arc7'])
     def v(name):return l[name]*(1-w)+u[name]*w
     score+=math.exp(-.5*(v('bto_chi2')+v('bfo_chi2')+(v('fuel_margin_kg')/1000)**2))
    result.append((score*drift[i]*p['r1_prior'].sum(axis=0)*(1-p['pod_eff'][i]),i))
   row,i=max(result,key=lambda x:x[0].max())
   q=next(r for r in read('summary')if float(r['step'])==step and r['stock']==stock and r['kind']=='reference'and r['m']=='1')
   assert (float(q['latitude']),float(q['offset']))==(lat[i],off[row.argmax()])
 print('integrity checks passed')
if __name__=='__main__':main()
