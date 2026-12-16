from model import *
import csv,json
bursts=list(csv.DictReader(open('data/call1_rx_bursts.csv')))
check=list(csv.DictReader(open('data/classes.csv')))[:51]
assert [(r['time_utc'],float(r['bfo_hz']),r['channel'].split('-')[1]) for r in bursts]==[(r['utc'],float(r['hz']),r['channel'])for r in check]
t=np.array([float(r['t_sec']) for r in bursts])-start
obs=np.array([float(r['bfo_hz']) for r in bursts])
status=np.array(['Status Report' in r['su_type'] for r in bursts])
assert len(t)==51 and t.min()==0 and t.max()==61 and status.sum()==6
def metrics(y):
 z=y-obs
 return [rms(z),rms(z-z.mean()),rms(z[status]),float(z.mean())]
rows=[]
for case,test in zip(cases,json.load(open('data/check.json')),strict=True):
 out=metrics(evaluate(t,case,[0]))
 assert np.max(np.abs(np.array(out[:2])-[test['rms_total_hz'],test['rms_shape_only_hz']]))<.015
 print(case,*np.round(out,3))
 rows.append([case,'level',*out])
with open('baseline.csv','w') as f:
 w=csv.writer(f);w.writerow('case profile rms shape status bias'.split());w.writerows(rows)
rows=[]
for r in json.load(open('frozen.json')):
 case=r['case'];c=np.array(r['coefficients'])
 p=Polynomial(c);q=p.integ()
 x=np.linspace(-1,1,10001)
 a=p.deriv()(x)*.00508/30.5
 height=(q(x)-q(-1))*30.5/60
 assert np.max(abs((np.gradient(height,61/10000)*60)[1:-1]-p(x)[1:-1]))<.0001
 y=evaluate(t,case,c)
 assert np.max(abs(y-evaluate(t,case,c,.125)))<.0001
 model=evaluate(t,(r['reference'],0),[0])
 vals=[case,r['reference'],r['degree'],r['error'],rms(y-model),max(abs(y-model)),*metrics(y),p(-1.),p(1.),min(p(x)),max(p(x)),max(abs(a)),height[-1],min(height),max(height),*[metrics(evaluate(t,case,c*scale))[0] for scale in (-1,.9,1.1)]]
 rows.append(vals)
 if r['reference']==206.15:print(case,r['degree'],*np.round(vals[4:9]+vals[12:16]+vals[-2:],3))
with open('scores.csv','w') as f:
 w=csv.writer(f);w.writerow('case reference degree uniform_model_rms model_rms max_difference rms shape status bias start_fpm end_fpm min_fpm max_fpm peak_accel_ms2 net_ft min_ft max_ft reversed_rms low_rms high_rms'.split());w.writerows(rows)
